# EdgeMind K3

[简体中文](README.md) · [Architecture](docs/architecture.md) · [Roadmap](ROADMAP.md) · [MIT License](LICENSE)

EdgeMind searches your local notes and shows the exact file and line behind each match. An optional llama.cpp server can turn the matching passages into a cited answer. The target device is the SpacemiT K3 Pico-ITX, a RISC-V board for on-device AI.

**Status** — The CLI, dashboard and system inventory have been tested on a PC. The model adapter has been tested against a mock loopback server. K3 deployment, acceleration, Qwen performance and power draw still need hardware validation.

![Local dashboard showing source lines and system resources](docs/dashboard.png)

The screenshot uses sample hardware values and real retrieval results from the included notes. The current UI and example notes are in Chinese.

## Quick start

Python 3.10+ is required. The CLI uses only the standard library.

```bash
git clone https://github.com/links1919/EdgeMind-K3.git
cd EdgeMind-K3
python edgemind.py "NVMe" -k 1
```

The top match is [storage.md, line 5](examples/notes/storage.md#L5). To search your own UTF-8 Markdown or TXT files, pass `--docs` with a directory. Keep private data outside this repository. BM25 ranks overlapping Chinese character pairs and alphanumeric words. Each query rescans the directory, so start with a small collection.

## Run the local dashboard

In an activated virtual environment, run the following commands.

```bash
python -m pip install -r requirements.txt
python scripts/check_env.py --require-web
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. The dashboard lets you search notes, change the result limit, refresh resource usage and opt into local generation. It has no authentication. Keep it on loopback on a trusted machine. Set `EDGEMIND_DOCS` before startup to change the notes directory.

## Optional model integration

Start [llama.cpp](https://github.com/ggml-org/llama.cpp) with a compatible local GGUF file, replacing the example path.

```bash
llama-server -m models/qwen.gguf --alias qwen-local --host 127.0.0.1 --port 8080
```

In another terminal, run `python edgemind.py "NVMe" --ask qwen-local`. For the dashboard, set `EDGEMIND_MODEL` to `qwen-local` before starting Uvicorn. The optional `EDGEMIND_MODEL_PORT` defaults to 8080. Only an explicit request with matches sends a question and numbered excerpts to the local chat endpoint. Verify model citations against the source lines.

## Reproduce the checks

```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python benchmarks/system_info.py
```

On the target, run `python scripts/check_env.py --require-riscv` to check the reported architecture. Hardware acceleration requires separate verification. The [six-week plan](ROADMAP.md) covers board bring-up, quantized Qwen measurements, retrieval evaluation and an offline demo.

Technical notes in Chinese cover [hardware](docs/hardware.md), [deployment](docs/deployment.md) and [benchmark methodology](docs/benchmark-plan.md).
