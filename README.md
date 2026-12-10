# Word 转 LaTeX · 重庆大学论文排版

`word-to-latex` 是一个 Codex 技能，可将 Word 初稿迁移为基于 `cquthesis` 的重庆大学课程论文、本科毕业设计（论文）或硕博学位论文。技能在转换前确认论文类型、学位和提交用途，并根据原稿迁移双语摘要、公式、图表、伪代码、代码清单和参考文献。

## 同一份演示稿的排版前后对照

《一阶低通滤波的时域响应与参数对比》使用合成信号，左列由 Microsoft Word 渲染原稿，右列截自 XeLaTeX 编译的学术硕士学位论文。表格和清单跨页的截图拼接了分页处的页面片段。

### 公式与伪代码

| Word 初稿 · 第 2 页 | LaTeX PDF · 第 15 页 |
| --- | --- |
| <img src="docs/comparison/equations-and-pseudocode-word.png" width="380" alt="Word 初稿中的公式与伪代码"> | <img src="docs/comparison/equations-and-pseudocode-latex.png" width="380" alt="LaTeX PDF 中的公式、伪代码和框外留白"> |

<details>
<summary>插图与三线表</summary>

| Word 初稿 · 第 3 页 | LaTeX PDF · 第 17–18 页 |
| --- | --- |
| <img src="docs/comparison/figures-and-table-word.png" width="380" alt="Word 初稿中的单图、子图和表格"> | <img src="docs/comparison/figures-and-table-latex.png" width="380" alt="LaTeX PDF 中的双语图题、子图和三线表"> |

</details>

<details>
<summary>Python 代码清单</summary>

| Word 初稿 · 第 2 页 | LaTeX PDF · 第 16 页 |
| --- | --- |
| <img src="docs/comparison/python-listing-word.png" width="380" alt="Word 初稿中的 Python 递推函数"> | <img src="docs/comparison/python-listing-latex.png" width="380" alt="LaTeX PDF 中带双语题名、行号和上下横线的递推函数"> |

</details>

<details>
<summary>附录 A 的跨页续表与附录 B 的跨页代码</summary>

| Word 初稿 · 第 4–5 页 | LaTeX PDF · 第 21–22 页 |
| --- | --- |
| <img src="docs/comparison/continued-table-word.png" width="380" alt="Word 初稿中参数扫描表的分页处"> | <img src="docs/comparison/continued-table-latex.png" width="380" alt="LaTeX PDF 中带中英文续表题名与重复表头的跨页表"> |

| Word 初稿 · 第 5 页 | LaTeX PDF · 第 23–24 页 |
| --- | --- |
| <img src="docs/comparison/continued-listing-word.png" width="380" alt="Word 初稿中参数扫描脚本的末尾"> | <img src="docs/comparison/continued-listing-latex.png" width="380" alt="LaTeX PDF 中代码清单的上下横线、续页题名和连续行号"> |

</details>

## 在 Codex 中安装

把本仓库克隆到用户技能目录中的 `word-to-latex` 文件夹，使该文件夹直接包含 `SKILL.md`。如果该目录已有本机版本，请先保留原版本。

```powershell
git clone https://github.com/LD-592114824/word-to-latex.git "$env:USERPROFILE/.agents/skills/word-to-latex"
```

然后在 Codex 中调用 `$word-to-latex`，提供 Word 初稿和可用的学校版式材料。学位与题名页选项见[格式选择说明](assets/workspace/template/raem_course_paper_latex/README_FORMAT_PROFILES.md)，操作规则见 [SKILL.md](SKILL.md)。

## 在 Windows 上预检

1. 把 [`assets/workspace`](assets/workspace) 复制到独立工作目录，并把 Word 初稿放到该副本的 `input/manuscript.docx`。
2. 安装 Python、XeLaTeX、BibTeX 及[模板所需的 TeX 宏包](assets/workspace/runtime/tex-packages-windows.txt)，并按 [SKILL.md](SKILL.md) 核对字体。在工作目录内执行：

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe .\scripts\run_pipeline.py --stage preflight
   ```

3. 检查 `build/document_manifest.json`，并将确认的论文类型和学位记入 `migration_config.yaml`。运行 `.\.venv\Scripts\python.exe .\scripts\run_pipeline.py --stage prepare` 生成干净的 LaTeX 工程，随后按原稿迁移内容、编译并核对 PDF。

模板附带历史示例章节、图片和参考文献，转换脚本保留了该示例的段落与公式映射。处理新稿时，应先按源稿重新确认这些映射和内容。`SKILL.md` 提到的旧版 Windows 交付包安装器属于独立交付包。通过本仓库安装时，可以按上述方式从虚拟环境运行 `scripts/run_pipeline.py`。
