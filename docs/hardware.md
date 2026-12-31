# 硬件条件与板端核对

| 用途 | 设备与准备 | 验证边界 |
| --- | --- | --- |
| 开发机 | 普通 PC、Python 3.10+，Web 另装依赖 | 可验证检索、页面和本机接口 |
| 目标平台 | SpacemiT K3 Pico-ITX，优先考虑 32 GB 配置 | 以实际收到的板卡、固件、系统镜像和可用内存为准 |
| 模型与笔记 | 先确认剩余空间，再按板卡接口和系统支持情况选用 NVMe | 记录模型、索引和原文所在分区，分开测加载与生成时间 |
| 功耗和散热 | 按板卡文档选择电源及散热方案，有条件时接入功率计 | 记录环境温度、散热方式和测量位置，缺少仪表时不估算瓦数 |

参考 [芯芽计划板卡介绍](https://www.spacemit.com/community/boardrequest) 和 [K3 Pico-ITX 板卡文档](https://www.spacemit.com/community/document/info?lang=zh&nodepath=ecohardware%2Fk3_series%2Fk3_pico%2Froot_overview.md)。

## 到板后先确认什么

在项目根目录执行下列命令，Web 依赖安装方法见[部署说明](deployment.md)。

```bash
python scripts/check_env.py --require-riscv --require-web
python benchmarks/system_info.py
```

第一条命令检查 Python 版本、模块是否可发现及系统报告的架构。普通 PC 上省略 `--require-riscv`。识别出 RISC-V 只说明运行环境报告了该架构，具体板型、向量扩展和推理加速路径仍需核对板卡与运行日志。

第二条命令输出 JSON，包含逻辑处理器数、内存总量与可用量、项目所在分区总量与剩余空间（字节）。若模型在其他分区，请另查该分区。脚本不采集用户名、主机名、序列号或网卡地址。
