# EdgeMind K3

[English](README_EN.md) · [系统架构图](docs/architecture.md) · [开发路线图](ROADMAP.md) · [MIT 许可证](LICENSE)

面向 **SpacemiT K3** 的本地个人 AI 计算中枢。第一个使用场景是查自己的实验笔记。输入一个问题，先看到相关原文和行号，再按需交给本机模型整理答案。整个流程可以在断网环境下运行。

**当前进度**　已在 PC 上验证命令行、FastAPI 工作台、来源定位和系统信息采集，用本机模拟服务测试了问答接口。K3 上的 Qwen 推理、硬件加速、内存占用和功耗均待实测。

![工作台中 NVMe 检索的原文出处和系统概览](docs/dashboard.png)

图中检索结果来自[示例笔记](examples/notes)，右侧硬件信息使用演示值。实际运行时显示本机数据。

## 运行示例

使用 Python 3.10 或更高版本，只依赖标准库。默认读取仓库内的两份示例笔记，无需模型、密钥或网络。

```bash
git clone https://github.com/links1919/EdgeMind-K3.git
cd EdgeMind-K3
python edgemind.py "迁移到 NVMe 前要做什么？" -k 1
```

实际检索输出如下，可在 [storage.md 第 5 行](examples/notes/storage.md#L5) 核对。

```text
[1] storage.md:5
迁移到 NVMe 前，先备份原始文档，再生成文件校验清单。复制后逐项核对校验值，确认无误再切换检索目录。
```

换一个问题，或用 `--docs` 指定自己的笔记目录。请将私人资料保存在仓库外，或使用已被 Git 忽略的 `data/` 目录。

```bash
python edgemind.py "首字延迟怎么测？"
python edgemind.py "模型无法加载" --docs examples/notes -k 2
python -m unittest discover -s tests -p "test_edgemind.py" -v
```

## 启动 Web 工作台

在已激活的 Python 虚拟环境中运行以下命令。首次安装和 Windows 操作步骤见[部署说明](docs/deployment.md)。

```bash
python -m pip install -r requirements.txt
python scripts/check_env.py --require-web
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

打开 <http://127.0.0.1:8000>，点击示例问题即可查看出处。工作台支持调整检索条数、切换本机问答、刷新内存与磁盘用量。仅供可信机器本地使用，无登录验证。

| 目录 | 功能 |
| --- | --- |
| [backend](backend) / [frontend](frontend) | FastAPI 接口与无需构建的本地页面 |
| [scripts](scripts) / [benchmarks](benchmarks) | RISC-V 运行环境检测、系统资源采集 |
| [tests](tests) | 检索、回环模型接口和 Web 测试，完整测试需安装 `requirements-dev.txt` |
| [docs](docs) | [硬件选型](docs/hardware.md)、[部署复现](docs/deployment.md)、[基准测试方案](docs/benchmark-plan.md) |

## 接入本地模型

可选步骤。准备好 [llama.cpp](https://github.com/ggml-org/llama.cpp) 的 `llama-server` 和与之兼容的 Qwen GGUF 权重后，把下方路径替换为本机文件路径，启动服务。

```bash
llama-server -m models/qwen.gguf --alias qwen-local --host 127.0.0.1 --port 8080
```

在另一个终端运行以下命令。

```bash
python edgemind.py "首字延迟怎么测？" --ask qwen-local
```

命令行会先打印原文。工作台需在启动前将环境变量 `EDGEMIND_MODEL` 设为 `qwen-local`。只有指定 `--ask` 或勾选模型问答并且命中原文时，程序才会向 `127.0.0.1` 的 `/v1/chat/completions` 发送问题和编号片段，默认端口为 8080。请使用自己信任的本机服务，并按原文核对模型引用。

## 原型如何工作

1. 递归读取指定目录下 UTF-8 编码的 Markdown 和 TXT，跳过空行、以 `#` 开头的行和隐藏路径。长行按 480 个字符分段，相邻片段重叠 40 个字符。
2. 中文按相邻双字切分，英文按单词切分。使用 BM25 对片段排序，保留相对路径和原始行号。
3. 返回最多 `-k` 条匹配结果。没有匹配时直接提示，不调用模型。

当前每次查询都会重新读取文档，适用于小规模笔记。词面匹配会漏掉同义表达，也可能因部分词语重合而误命中。下一步将用固定问题集对比关键词检索和向量检索。

## 为什么选 K3

个人知识库要兼顾常驻运行、文件访问和生成时的内存峰值。计划使用 [K3 Pico-ITX](https://www.spacemit.com/community/document/info?lang=zh&nodepath=ecohardware%2Fk3_series%2Fk3_pico%2Froot_overview.md)，把模型与文档放在本地存储上，评估 RISC-V 环境下检索与推理同时运行时的响应时间、内存和整机功耗。

| 阶段 | 要验证的问题 | 计划交付 |
| --- | --- | --- |
| 第 1 周 | 板端能否复现 PC 上的检索结果？ | 系统配置、测试日志、离线运行步骤 |
| 第 2–3 周 | 不同量化模型的等待时间和内存开销是多少？ | Qwen 部署脚本、首字延迟与生成速度记录 |
| 第 4–5 周 | 向量检索能否找回同义改写的问题？ | 带出处的评测集、检索对比表 |
| 第 6 周 | 断网后能否稳定完成文件检索和问答？ | 复现文档、演示视频和已知限制 |

后续再扩展到 AI NAS 和本地智能体。先让智能体输出文件分类建议与变更预览，保留人工确认步骤。详细实验条件见 [K3 验证计划](docs/benchmark-plan.md)。
