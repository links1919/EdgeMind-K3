"""Read-only dashboard API. Run on 127.0.0.1 only."""

import http.client

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, ConfigDict, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from benchmarks.system_info import snapshot
from edgemind import DEFAULT_NOTES, ask, read_notes, search
from scripts.check_env import is_riscv
from . import config

app = FastAPI(title="EdgeMind K3", docs_url=None, redoc_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


@app.middleware("http")
async def protect_local_data(request: Request, call_next):
    origin = request.headers.get("origin")
    if origin and origin != f"{request.url.scheme}://{request.headers.get('host')}":
        return Response(status_code=403)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.get("/")
def index():
    return FileResponse(config.FRONTEND / "index.html")


@app.get("/app.js")
def javascript():
    return FileResponse(config.FRONTEND / "app.js", media_type="text/javascript")


@app.get("/style.css")
def stylesheet():
    return FileResponse(config.FRONTEND / "style.css", media_type="text/css")


def notes():
    try:
        return list(read_notes(config.NOTES))
    except (ValueError, OSError) as exc:
        raise HTTPException(503, "请检查笔记目录、读取权限和 UTF-8 编码。") from exc


@app.get("/api/status")
def status():
    host = snapshot()
    passages = notes()
    return {
        "host": host,
        "riscv": is_riscv(host["machine"]),
        "sample": config.NOTES == DEFAULT_NOTES,
        "documents": len({p.source for p in passages}),
        "passages": len(passages),
        "model": config.MODEL or None,
    }


class Query(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=500)
    limit: int = Field(default=3, ge=1, le=10)
    generate: bool = False


@app.post("/api/search")
def query(body: Query):
    if body.generate and not config.MODEL:
        raise HTTPException(409, "尚未配置本机模型，请先关闭模型问答。")
    hits = search(notes(), body.question, body.limit)
    answer = warning = None
    if hits and body.generate:
        try:
            answer = ask(body.question, hits, config.MODEL, config.MODEL_PORT)
        except (OSError, ValueError, http.client.HTTPException):
            warning = "本机模型未能回答，请检查服务和模型别名。下方保留了原文。"
    return {"hits": hits, "answer": answer, "warning": warning}
