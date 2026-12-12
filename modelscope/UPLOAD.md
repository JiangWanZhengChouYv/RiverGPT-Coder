# ModelScope 上传准备

ModelScope 仓库使用和 Hugging Face 相同的 safetensors 权重，只是多一个 `configuration.json`。本目录已经放好这个文件。

## 上传内容

把融合模型目录中的以下文件放进 ModelScope 模型仓库：

- `config.json`
- `model.safetensors`（2.9GB，需要 Git LFS）
- `model.safetensors.index.json`
- `tokenizer.json`
- `tokenizer_config.json`
- `chat_template.jinja`
- `README.md`（可以直接用仓库根目录的 `MODEL_CARD.md`）
- `configuration.json`（本目录）

不要把本地 adapter、训练数据或 GGUF 放进这个仓库。

## 步骤

1. 登录 [ModelScope](https://www.modelscope.cn/)，创建一个公开的模型仓库，例如 `<你的用户名>/RiverGPT-Coder-1.5B`。
2. 按仓库页面给出的方式上传：
   - 网页上传，或
   - `git clone` 仓库后，用 Git LFS 跟踪 `*.safetensors`，复制文件、提交并推送。
3. 确认 `README.md` 的 frontmatter、模型卡和权重都在仓库根目录。
4. 在 ModelScope 仓库里补上 GitHub 和 Hugging Face 链接，方便对照。

## 说明

- 权重是标准 Hugging Face safetensors，ModelScope 的 `transformers` 推理链路可以直接加载。
- 量化版本（Q4 GGUF）计划在正式发布时再提供，不放进这个仓库。
- 本文件只是准备说明，不代表已经创建 ModelScope 仓库。
