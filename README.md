# RiverGPT-Coder

**RiverGPT-Coder:1.5b** 是一个面向 [RideCPP](https://github.com/JiangWanZhengChouYv/RideCPP) 的本地 C++ 行内补全模型：在 Qwen2.5-Coder-1.5B 上用 4-bit QLoRA 做 FIM（fill-in-the-middle）微调，目标是单文件算法题和课程作业代码。

> **状态：研究性试点。** 已经能明显改善续写风格和 FIM 格式，但还不是生产级补全模型；语义错误和重复仍会出现。

## 模型

- 基座：`Qwen/Qwen2.5-Coder-1.5B`（Apache-2.0）
- 方法：MLX QLoRA，4-bit，LoRA rank 8，只训练 8 层，约 2.64M 可训练参数（0.171%）
- 目标：FIM，`<|fim_prefix|>前缀<|fim_suffix|>后缀<|fim_middle|>中间<|fim_pad|>`
- 计划中的 Ollama 名称：`rivergpt-coder:1.5b`
- 权重托管：Hugging Face（待作者创建账号后上传）

## 试点结果

20 条 held-out FIM 提示，和原始 1.5B-4bit 对比：

| 指标 | 原始模型 | RiverGPT-Coder 试点 |
|---|---:|---:|
| 平均 SequenceMatcher 相似度 | 0.145 | **0.532** |
| 完全匹配 | 0/20 | 0/20 |
| 输出中的 `;;` | 0 | 0 |
| 生成峰值内存 | 1.64 GB | 2.00 GB |

训练资源（受测试机限制）：训练峰值 **2.38 GB**，进程 RSS 1.15 GB，CPU 峰值 **60.5%**，工作区磁盘 **1.4 GB**。

数据：530 个去重文件，1200 训练 / 125 验证 / 130 测试条 FIM 样本。

这些数字说明微调方向有效，但样本量和训练步数都很小。更多对比和失败案例见 [results/pilot.md](results/pilot.md)。

## 仓库结构

```
scripts/prepare_data.py     从许可代码生成 FIM 数据集
scripts/train_limited.py    带 MLX 内存上限的训练入口
scripts/train_pilot.sh      试点训练命令
scripts/eval_pilot.py       base / LoRA 生成对比
scripts/download_data.sh    克隆许可明确的代码仓库
configs/                    训练参数说明
results/pilot.md            试点结果与失败案例
ollama/Modelfile            Ollama 导入模板（GGUF LoRA）
samples/                    少量 FIM 样例
```

数据、适配器、模型权重和克隆的源码都不进仓库。

## 快速开始

要求：macOS（Apple Silicon）、Python 3.12、约 2 GB 空闲内存和 5 GB 磁盘。

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
bash scripts/download_data.sh
RIVERGPT_WS="$PWD" .venv/bin/python scripts/prepare_data.py
```

训练试点（默认 100 步）：

```bash
RIVERGPT_WS="$PWD" ITERS=100 bash scripts/train_pilot.sh
```

评测：

```bash
RIVERGPT_WS="$PWD" .venv/bin/python scripts/eval_pilot.py \
  --adapter "$PWD/adapters/rivergpt-coder-1.5b" \
  --out "$PWD/results/eval-tuned.json" --limit 20
```

`prepare_data.py` 和 `eval_pilot.py` 默认以仓库根目录为工作区；设置 `RIVERGPT_WS` 可以改用其他目录。

## 接入 Ollama

训练完成后需要把 LoRA 适配器转成 GGUF，放到 `ollama/` 下，然后：

```bash
ollama create rivergpt-coder:1.5b -f ollama/Modelfile
```

`Modelfile` 使用的是 `qwen2.5-coder:1.5b` 作为基座；适配器必须与基座的架构和分词器一致。具体转换步骤见后续更新。

## 数据许可

试点只使用许可明确的代码：

- [TheAlgorithms/C-Plus-Plus](https://github.com/TheAlgorithms/C-Plus-Plus) — MIT
- [kth-competitive-programming/kactl](https://github.com/kth-competitive-programming/kactl) — CC0-1.0

下一轮计划加入另外四个许可明确的仓库，详见 [DATA_LICENSES.md](DATA_LICENSES.md)。仓库本身不提交这些源码。

## 已知限制

- 只在 C++ 上训练，样本以算法实现和竞赛库为主。
- 训练上下文是光标前约 1600 字符、后约 900 字符；还不是项目级检索。
- 100 步、1200 条样本的试点很容易过拟合，语义正确性没有保证。
- 没有用 clangd 做候选校验；语法正确不等于语义正确。
- 基座模型是 Apache-2.0；适配器权重按同样许可发布，具体以 HF 模型卡为准。

## 许可

本仓库的训练与评测代码使用 [MIT License](LICENSE)。基座模型 Qwen2.5-Coder-1.5B 使用 Apache-2.0；训练数据来自上表中的 MIT/CC0 仓库。
