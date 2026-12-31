import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx

from backend import config
from backend.main import app
from edgemind import DEFAULT_NOTES
from scripts.check_env import is_riscv


class DashboardTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        settings = patch.multiple(config, NOTES=DEFAULT_NOTES, MODEL="", MODEL_PORT=8080)
        settings.start()
        self.addCleanup(settings.stop)
        self.client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1:8000"
        )
        self.addAsyncCleanup(self.client.aclose)

    async def search(self, **options):
        return await self.client.post("/api/search", json={"question": "NVMe", **options})

    async def test_status_and_assets(self):
        for path in ("/", "/style.css", "/app.js"):
            res = await self.client.get(path)
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res.headers["cache-control"], "no-store")
        status = (await self.client.get("/api/status")).json()
        self.assertEqual(status["documents"], 2)
        self.assertTrue(status["sample"])
        self.assertGreater(status["host"]["memory_total"], 0)
        self.assertNotIn("hostname", status["host"])

    async def test_search_and_validation(self):
        response = await self.search(limit=1)
        self.assertEqual(response.json()["hits"][0]["line"], 5)
        for field in ({"limit": 11}, {"question": " "}, {"docs": ".."}, {"port": 9000}):
            self.assertEqual((await self.search(**field)).status_code, 422)
        self.assertEqual((await self.search(generate=True)).status_code, 409)

    async def test_model_opt_in(self):
        with patch.object(config, "MODEL", "mock"), patch("backend.main.ask", return_value="ok") as ask:
            await self.search()
            await self.search(question="zxy321", generate=True)
            ask.assert_not_called()
            answer = await self.search(generate=True)
            self.assertEqual(answer.json()["answer"], "ok")
            ask.assert_called_once()
            self.assertEqual(ask.call_args.args[2:], ("mock", 8080))

    async def test_model_failure_preserves_hits(self):
        with patch.object(config, "MODEL", "mock"), patch("backend.main.ask", side_effect=TimeoutError):
            data = (await self.search(generate=True)).json()
            self.assertTrue(data["warning"])
            self.assertEqual(data["hits"][0]["source"], "storage.md")

    async def test_missing_directory_is_not_disclosed(self):
        with TemporaryDirectory() as tmp, patch.object(config, "NOTES", Path(tmp) / "secret"):
            response = await self.search()
            self.assertEqual(response.status_code, 503)
            self.assertNotIn("secret", response.text)

    async def test_origin_and_host(self):
        res = await self.client.get("/api/status", headers={"host": "example.com"})
        self.assertEqual(res.status_code, 400)
        res = await self.client.post("/api/search", headers={"origin": "https://example.com"})
        self.assertEqual(res.status_code, 403)

    def test_architecture(self):
        self.assertTrue(is_riscv("riscv64"))
        self.assertFalse(is_riscv("AMD64"))
