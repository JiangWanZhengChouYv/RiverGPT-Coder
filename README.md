# RiverGPT-Coder

**RiverGPT-Coder:1.5b** 是一个面向 [RideCPP](https://github.com/JiangWanZhengChouYv/RideCPP) 的本地 C++ 行内补全模型：在 Qwen2.5-Coder-1.5B 上用 4-bit QLoRA 做 FIM（fill-in-the-middle）微调，目标是单文件算法题和课程作业代码。

> **状态：研究性试点。** 已经能明显改善续写风格和 FIM 格式，但还不是生产级补全模型；语义错误和重复仍会出现。

Hugging Face 权重：[MarkZhang0520/RiverGPT-Coder-1.5B](https://huggingface.co/MarkZhang0520/RiverGPT-Coder-1.5B)

MLX LoRA 适配器：[MarkZhang0520/RiverGPT-Coder-1.5B-LoRA](https://huggingface.co/MarkZhang0520/RiverGPT-Coder-1.5B-LoRA)

GGUF Q4_K_M：Hugging Face [1.5B](https://huggingface.co/MarkZhang0520/RiverGPT-Coder-1.5B-GGUF) · [0.5B](https://huggingface.co/MarkZhang0520/RiverGPT-Coder-0.5B-GGUF)；ModelScope [1.5B](https://modelscope.cn/models/MarkZhang0520/RiverGPT-Coder-1.5B-GGUF) · [0.5B](https://modelscope.cn/models/MarkZhang0520/RiverGPT-Coder-0.5B-GGUF)

ModelScope 主模型镜像待上传；GGUF 已在 ModelScope 可用。上传步骤见 [modelscope/UPLOAD.md](modelscope/UPLOAD.md)。

## 当前最佳检查点

`rivergpt-coder-1.5b` 使用从 pilot 适配器继续训练 100 步的 **v3**：

- 核心数据：TheAlgorithms、kactl、code-library，2139 条训练样本
- Adam，学习率 1e-5，最大序列 1400，batch 1，LoRA rank 8 / 8 层
- 训练稳定，验证 loss 0.678 → 0.539

30 条 held-out 提示上的对比：

| 指标 | 原始 1.5B-4bit | RiverGPT-Coder v3 |
|---|---:|---:|
| 固定测试集平均相似度 | 0.140 | **0.662** |
| 完整程序测试集平均相似度 | 0.123 | **0.608** |
| 输出中的 `;;` | 0 | 0 |
| 生成峰值内存 | 1.63 GB | 1.94 GB |

评估使用 30 条样本，指标是 `difflib.SequenceMatcher` 对期望行与生成行的相似度；样本量小，数字只用于方向性比较。

## 做过哪些实验

| 版本 | 数据 / 步数 | 固定集 | 程序集 | 结论 |
|---|---|---:|---:|---|
| base | 无 | 0.140 | 0.123 | 基线 |
| pilotpad | 2 库 / 100 | 0.578 | — | 第一个可用适配器 |
| 500 步 | 6 库 / 500 | — | — | 约 350 步后 NaN，作废 |
| v2 | 6 库 / 100 | 0.245 | — | 数据分布把模型带偏 |
| **v3** | **core / 100** | **0.662** | **0.608** | **当前最佳** |
| v4 | core / 200 | 0.610–0.655 | — | 继续训练轻微退化 |
| prog | 完整程序 / 100 | 0.587 | 0.509 | 退化 |
| mix | core+程序 50/50 / 100 | 0.603 | 0.546 | 退化 |
| rank16 | mix / 100 | 0.486 | 0.556 | 容量翻倍仍不如 v3 |
| 0.5B | core / 200 | 0.547 | 0.455 | 轻量选项，仍低于 1.5B |

结论：即使把 LoRA 提升到 rank 16 / 16 层（10.55M 可训练参数），也仍然不如 v3。瓶颈不是容量，而是数据质量、训练目标和评估方式；下一步应该做数据清洗、语法/符号校验和更可靠的评估集，而不是继续堆数据或参数。

0.5B 版本适合内存紧张或需要更快响应的机器：训练峰值 1.98GB、进程 RSS 0.62GB、CPU 87.4%，生成峰值约 1.06GB；质量明显低于 1.5B v3，所以默认仍推荐 1.5B。

完整记录见 [results/pilot.md](results/pilot.md)。

## 数据

训练脚本从以下许可明确的仓库生成 FIM 数据，仓库本身不提交这些源码：

- 算法实现 / 库：TheAlgorithms（MIT）、kactl（CC0）、code-library（MIT）、cp-notebook（CC0）、cp-book（CC0）、NyaanNyaan library（CC0）
- 完整题解程序：omonimus1（Apache-2.0）、afrozchakure（MIT）、SH-anonta（MIT）、ks-iitjmu/MyCSES（MIT）、sobhanbera（MIT）、Manwe56（Apache-2.0）、deveshsangwan（CC0）、derekxu16（Apache-2.0）

许可证明细见 [DATA_LICENSES.md](DATA_LICENSES.md)。

## 仓库结构

```
scripts/prepare_data.py     生成 FIM 数据集（支持来源白名单与只收完整程序）
scripts/train_limited.py    带 MLX 内存上限的训练入口
scripts/train_pilot.sh      默认训练命令
scripts/eval_pilot.py       base / LoRA 生成对比
scripts/download_data.sh    克隆全部许可仓库
configs/pilot.md            训练参数与实验配方
results/pilot.md            实验记录、资源占用、失败案例
ollama/Modelfile            Ollama 导入模板（GGUF LoRA）
samples/                    少量 FIM 样例
```

## 快速开始

要求：macOS（Apple Silicon）、Python 3.12、约 2 GB 空闲内存和 5 GB 磁盘。

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
bash scripts/download_data.sh

# core 数据：三个最接近单文件算法的仓库
RIVERGPT_WS="$PWD" RIVERGPT_SOURCES="TheAlgorithms-C-Plus-Plus,kactl,code-library" \
  .venv/bin/python scripts/prepare_data.py
```

从零训练 pilot：

```bash
RIVERGPT_WS="$PWD" DATA="$PWD/data" LR=1e-4 ITERS=100 bash scripts/train_pilot.sh
```

当前最佳 v3 是在 pilot 适配器基础上继续训练：

```bash
RIVERGPT_WS="$PWD" DATA="$PWD/data_core" LR=1e-5 ITERS=100 \
  RESUME_ADAPTER="$PWD/adapters/pilotpad/adapters.safetensors" \
  bash scripts/train_pilot.sh
```

更完整的复现命令见 [configs/pilot.md](configs/pilot.md)。

## 接入 Ollama

训练完成后需要把 LoRA 适配器转成 GGUF，放到 `ollama/` 下，然后：

```bash
ollama create rivergpt-coder:1.5b -f ollama/Modelfile
```

`Modelfile` 使用 `qwen2.5-coder:1.5b` 作为基座；适配器必须与基座的架构和分词器一致。具体转换步骤待 Hugging Face 权重发布后补充。

## 已知限制

- 只在 C++ 上训练，样本以算法实现和竞赛代码为主。
- 训练上下文是光标前约 1600 字符、后约 900 字符；还不是项目级检索。
- 30 条样本的评估波动较大；0.662 不是大规模基准。
- 没有用 clangd 做候选校验；语法正确不等于语义正确。
- 基座模型是 Apache-2.0；适配器权重按同样许可发布，具体以 HF 模型卡为准。

## 许可

本仓库的训练与评测代码使用 [MIT License](LICENSE)。基座模型 Qwen2.5-Coder-1.5B 使用 Apache-2.0；训练数据来自上表中的 MIT/CC0/Apache-2.0 仓库。
