# 部署与复现

以下命令在仓库根目录运行。准备 Python 3.10 或更新版本。只体验命令行时无需安装依赖，运行 `python edgemind.py "首字延迟怎么测？"` 即可。

## 1. 创建独立环境

Windows PowerShell 可直接使用虚拟环境内的 Python，无需修改执行策略。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Linux 或 macOS 使用以下命令。RISC-V 上如缺少预编译包，先核对系统镜像、Python 版本与发行版可用的编译工具。板端安装流程待实测。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

打开 <http://127.0.0.1:8000>，点击 NVMe 示例，第一条应定位到 `storage.md` 第 5 行。按 Ctrl+C 停止。安装依赖需要软件包来源，准备好依赖和可选权重后可离线运行。页面不使用外部字体或 CDN。

## 2. 接入自己的资料与模型

默认只读 `examples/notes`。如需切换，启动 Web 服务前设置环境变量，修改后重启。只选择自己信任的小型纯文本目录，私人笔记放在仓库外或已忽略的 `data/` 目录中。

| 变量 | 默认值 | 作用 |
| --- | --- | --- |
| `EDGEMIND_DOCS` | `examples/notes` | UTF-8 格式的 Markdown 和 TXT 目录 |
| `EDGEMIND_MODEL` | 空 | 非空时允许勾选问答，必须匹配服务端别名 |
| `EDGEMIND_MODEL_PORT` | 8080 | 本机推理服务端口，独立于 Web 端口 |

先准备兼容的 GGUF 文件和 llama-server，在独立终端运行以下命令，替换模型文件路径。

```bash
llama-server -m models/qwen.gguf --alias qwen-local --host 127.0.0.1 --port 8080
```

在工作台终端设置模型别名。PowerShell 用 `$env:EDGEMIND_MODEL="qwen-local"`，Bash 用 `export EDGEMIND_MODEL=qwen-local`。重新启动工作台，勾选模型问答后检索。程序只向本机发送问题和编号原文。请确保本机模型服务本身可信，并核对模型给出的引用。

## 3. 测试与排查

下文 `python` 指虚拟环境的解释器。未激活的 Windows 环境请改用 `.\.venv\Scripts\python.exe`。

```bash
python -m pip install -r requirements-dev.txt
python scripts/check_env.py --require-web
python benchmarks/system_info.py
python -m unittest discover -s tests -v
```

- 无法打开页面时，核对启动端口和地址，使用 http 访问，不要直接双击 HTML。
- 目录读取失败时，确认目录存在、文件编码为 UTF-8 且服务进程有读权限。
- 只想跑无依赖的核心测试时，使用 `python -m unittest discover -s tests -p "test_edgemind.py" -v`。测试中的模型回答来自模拟服务。
- 板端测试按[硬件核对](hardware.md)和[基准方案](benchmark-plan.md)执行。
