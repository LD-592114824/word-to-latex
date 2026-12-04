# Word 转 LaTeX · 重庆大学论文排版

`word-to-latex` 是一个 Codex 技能，用于把 Word 初稿迁移到基于 `cquthesis` 的重庆大学 LaTeX 工程。技能配套的模板以课程论文为示例，包含双语摘要、图表、公式、伪代码与参考文献的排版规则。迁移其他论文类型时，应以目标论文的模板和要求为准。

## 在 Codex 中安装

把本仓库克隆到用户技能目录中的 `word-to-latex` 文件夹，使该文件夹直接包含 `SKILL.md`。如果该目录已有本机版本，请先保留原版本。

```powershell
git clone https://github.com/LD-592114824/word-to-latex.git "$env:USERPROFILE/.agents/skills/word-to-latex"
```

然后在 Codex 中调用 `$word-to-latex`，并提供 Word 初稿以及已有的 LaTeX 模板或参考 PDF。使用规则见 [SKILL.md](SKILL.md)。

## 在 Windows 上预检

1. 把 [`assets/workspace`](assets/workspace) 复制到独立工作目录，并把 Word 初稿放到该副本的 `input/manuscript.docx`。
2. 安装 Python、XeLaTeX、BibTeX 及[模板所需的 TeX 宏包](assets/workspace/runtime/tex-packages-windows.txt)，并按 [SKILL.md](SKILL.md) 核对字体。在工作目录内执行：

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   powershell -NoProfile -File .\migrate-paper.ps1 -Stage preflight -Python (Resolve-Path .\.venv\Scripts\python.exe).Path
   ```

3. 检查 `build/document_manifest.json`。根据新稿核对章节、前置信息、公式映射、图表和参考文献，再继续转换、编译和 PDF 复核。

模板附带历史示例章节、图片和参考文献，转换脚本保留了该示例的段落与公式映射。处理新稿时，应先按源稿重新确认这些映射和内容。`SKILL.md` 提到的旧版 Windows 交付包安装器属于独立交付包，通过本仓库安装时可直接使用上述虚拟环境和 `-Python` 参数。
