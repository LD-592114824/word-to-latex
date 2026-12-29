# Word 转 LaTeX · 重庆大学论文排版

`word-to-latex` 是一个 Codex 技能，可将 Word 初稿迁移为基于 `cquthesis` 的重庆大学课程论文、本科毕业设计（论文）或硕博学位论文。技能在转换前确认论文类型、学位和提交用途，并根据原稿迁移双语摘要、公式、图表、伪代码、代码清单和参考文献。

## Word 初稿与 LaTeX 成稿对照

《一阶低通滤波的时域响应与参数对比》用合成信号演示学术硕士论文排版。左侧是 Microsoft Word 渲染的初稿，右侧是当前模板用 XeLaTeX 编译的 PDF。两侧均保留整张 A4 页面，点击图片可放大。

[浏览全部页面](docs/comparison/README.md) · Word 共 5 页，LaTeX 共 20 页。下文按内容配对，页次从文件首页算起，包含题名页和前置页。

### 插图与分图

| Word 初稿 · 第 3 页 | LaTeX PDF · 第 14 页 |
| :---: | :---: |
| <a href="docs/comparison/word-03.png"><img src="docs/comparison/word-03.png" width="408" alt="Word 初稿，第 3 页整页"></a> | <a href="docs/comparison/latex-14.png"><img src="docs/comparison/latex-14.png" width="408" alt="LaTeX PDF，第 14 页整页"></a> |

两幅分图保持原始比例，等高并排，间隔 6 mm。双语图题在图下，原稿同页的表格排在 PDF 下一页。

### 公式与伪代码

| Word 初稿 · 第 2 页 | LaTeX PDF · 第 12 页 |
| :---: | :---: |
| <a href="docs/comparison/word-02.png"><img src="docs/comparison/word-02.png" width="408" alt="Word 初稿，第 2 页整页"></a> | <a href="docs/comparison/latex-12.png"><img src="docs/comparison/latex-12.png" width="408" alt="LaTeX PDF，第 12 页整页"></a> |

公式按章编号，算法标出输入、输出和步骤。对应的 Python 函数从 PDF 第 13 页开始。

### 更多整页对照

<details>
<summary>题名与中文摘要</summary>

| Word 初稿 · 第 1 页 | LaTeX PDF · 第 4 页 |
| :---: | :---: |
| <a href="docs/comparison/word-01.png"><img src="docs/comparison/word-01.png" width="408" alt="Word 初稿，第 1 页整页"></a> | <a href="docs/comparison/latex-04.png"><img src="docs/comparison/latex-04.png" width="408" alt="LaTeX PDF，第 4 页整页"></a> |

</details>

<details>
<summary>英文摘要</summary>

| Word 初稿 · 第 1 页 | LaTeX PDF · 第 5 页 |
| :---: | :---: |
| <a href="docs/comparison/word-01.png"><img src="docs/comparison/word-01.png" width="408" alt="Word 初稿，第 1 页整页"></a> | <a href="docs/comparison/latex-05.png"><img src="docs/comparison/latex-05.png" width="408" alt="LaTeX PDF，第 5 页整页"></a> |

</details>

<details>
<summary>Python 代码清单</summary>

| Word 初稿 · 第 2 页 | LaTeX PDF · 第 13 页 |
| :---: | :---: |
| <a href="docs/comparison/word-02.png"><img src="docs/comparison/word-02.png" width="408" alt="Word 初稿，第 2 页整页"></a> | <a href="docs/comparison/latex-13.png"><img src="docs/comparison/latex-13.png" width="408" alt="LaTeX PDF，第 13 页整页"></a> |

</details>

<details>
<summary>三线表与双语表题</summary>

| Word 初稿 · 第 3 页 | LaTeX PDF · 第 15 页 |
| :---: | :---: |
| <a href="docs/comparison/word-03.png"><img src="docs/comparison/word-03.png" width="408" alt="Word 初稿，第 3 页整页"></a> | <a href="docs/comparison/latex-15.png"><img src="docs/comparison/latex-15.png" width="408" alt="LaTeX PDF，第 15 页整页"></a> |

</details>

<details>
<summary>附录 A · 参数扫描表首页</summary>

| Word 初稿 · 第 4 页 | LaTeX PDF · 第 18 页 |
| :---: | :---: |
| <a href="docs/comparison/word-04.png"><img src="docs/comparison/word-04.png" width="408" alt="Word 初稿，第 4 页整页"></a> | <a href="docs/comparison/latex-18.png"><img src="docs/comparison/latex-18.png" width="408" alt="LaTeX PDF，第 18 页整页"></a> |

</details>

<details>
<summary>附录 A、B · 续表与代码清单首页</summary>

| Word 初稿 · 第 5 页 | LaTeX PDF · 第 19 页 |
| :---: | :---: |
| <a href="docs/comparison/word-05.png"><img src="docs/comparison/word-05.png" width="408" alt="Word 初稿，第 5 页整页"></a> | <a href="docs/comparison/latex-19.png"><img src="docs/comparison/latex-19.png" width="408" alt="LaTeX PDF，第 19 页整页"></a> |

</details>

<details>
<summary>附录 B · 跨页代码与连续行号</summary>

| Word 初稿 · 第 5 页 | LaTeX PDF · 第 20 页 |
| :---: | :---: |
| <a href="docs/comparison/word-05.png"><img src="docs/comparison/word-05.png" width="408" alt="Word 初稿，第 5 页整页"></a> | <a href="docs/comparison/latex-20.png"><img src="docs/comparison/latex-20.png" width="408" alt="LaTeX PDF，第 20 页整页"></a> |

</details>

[查看中英文题名页、声明样张、目录和图表索引](docs/comparison/README.md#front)。演示稿的个人信息和签名留空，正式归档须使用学校外封面及系统签署件。

## 图表动态排版与固定图题

运行 `compile` 或 `all` 时，脚本根据编译后的 PDF 在完整自然段之间试排图表，并在模板允许的范围内调整图宽和表格列宽。默认按以下规则验收。

- 默认开启跨页联动。遇到页底超一行时，脚本会回看同章前几页，联合移动图表和等比调整图宽，整组编译验证。缺少可靠段落锚点时保留局部试排。原图全文复验通过才回写。
- 各类插图先按原档试排，必要时依次启用 5%、10% 的等比图宽例外。以原档边界和 Word 登记宽度为基准，例外不叠加。版心和双列 6 mm 间距保持固定。
- 禁止通过调整字距减少留白。试排时固定正文及其自然断行，取消自动增减正文行数的候选。保留模板两端对齐。若仍有超限页，交付复核稿并列明页码和余量。
- 每幅图、每排分图和每张表都应在首次引用之后 1.5 页内。图限于首引所在的最深标题及其下级范围，表格限于同章。
- 单图沿用 2/3 版或全版，双列分图沿用半版。中英文图题分别连续排印，自动折行，单行居中，多行两端对齐、末行居中。不得拆分图题来调整分页。
- 同页相邻的独立图表之间留一行。正文各章内部页面底部最多留一行，研究生论文按 20 bp 核验，章末页允许自然留白。

在工作副本中查看 `build/float_layout.md` 和 `build/whitespace_review.md`。如有超限页，按[图表排版与复核说明](assets/workspace/template/raem_course_paper_latex/README_FLOAT_LAYOUT.md)继续调整并重新编译。达到试排次数上限不能证明无解。

在 `assets/workspace` 下安装依赖后，可执行 `python -B scripts/test_layout_search.py` 运行回归测试。执行 `python -B scripts/test_linked_layout.py` 可检查联动配置、图宽边界和跨页段落。安装 XeLaTeX 及模板字体后，后一条命令还会新建临时工程，用模板自带的插图编译四图一表样稿并复核成稿，无需提供论文原稿。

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
