# 论文部件和身份选项

生成工程时，先确认课程论文或学位论文。学位论文再确认本科、学术硕士、专业硕士、学术博士或专业博士。凡是用户已经明确给出的选项，直接记录在 `migration_config.yaml`。

| 情况 | 配置与排版 |
| --- | --- |
| 课程论文 | `type: course_paper`。中文摘要页上方排题名，正文页眉为“重庆大学研究生课程论文”。 |
| 本科毕业设计或论文 | `degree: bachelor`。`undergraduate_style` 为 `science_engineering`（理工类编号）或 `humanities`（文科类编号）。题名页有学号，并可列出助理指导教师和校外指导教师。页眉为“重庆大学本科学生毕业设计（论文）”。 |
| 学术硕士、学术博士 | `master_academic` 或 `doctor_academic`。题名页填写学科门类和学科名称，有学院确认的合作导师时填对应字段。页眉使用对应的硕士或博士学位论文名称。 |
| 专业硕士、专业博士 | `master_professional` 或 `doctor_professional`。题名页填写专业学位类别，适用时列专业领域和兼职导师。英文题名页使用专业学位用语。同一级别的学术学位与专业学位共用页眉称谓。 |
| 盲审 | `blind_review: true`。按需提供经核对的 `input/blind-outer-cover.pdf` 和 `input/blind-title-pages.pdf`。内置题名页自动处理姓名、学号、导师和答辩委员会主席字段。整个附录、致谢和签署声明均省略。复核正文、自引、图表、附录、文件属性以及实际分发的材料。 |
| 经确认的涉密论文 | `confidential: true`。按学校要求提供 `input/confidential-outer-cover.pdf`、`input/confidential-title-pages.pdf` 和 `input/confidential-approved-declaration.pdf`。缺少学校表单时，先按草稿处理，正式输出前核对密级、期限及声明版本。 |

同等学力、国际生、联合培养或学院有特殊表单时，以其提供的题名页或格式文件为准。根据原稿和本专业的要求整理成果附件。学硕可按原材料列学术成果，专硕可列原稿实有的工程实践、应用验证或实践成果。正文事实和结果以原稿为准。

## 独创性声明和使用授权书

重庆大学 2023 年修订标准第 3.1.1 节将这两份表单列在英文题名页之后、中文摘要之前。第 3.2.3 节规定采用研究生管理信息系统的公开、缓公开或涉密版本，由作者和导师亲笔签名，并按论文公开情况填写。

- 在 `document.declaration_version` 记录 `public`（公开）、`embargoed`（缓公开）或 `confidential`（涉密）。涉密还应按学校已确认的提交方式启用 `document.confidential`。
- 公开或缓公开的签署 PDF 放到 `input/approved-declaration.pdf`，涉密放到 `input/confidential-approved-declaration.pdf`。已生成的工程也可放到 `contents/` 下相同位置。双面版将每张单面表单从右页起排。技能的 `compile` 阶段识别已经留空的背页，并补上缺少的背页。
- 公开排版稿由 `\cquauthpage` 读取 `contents/declaration-public-draft.tex`，用可编辑文字和线条复刻 `authscan.pdf`。独创性声明和使用授权书共一张 A4。两处标题基线分别为 85.74、319.74 bp，正文 12 bp 宋体、18 bp 行距，首行分别从 121.96、355.96 bp 起排。核对题名跨行下划线、签字及日期、信息栏和页底说明。参考表的旧说明保留了“最后一页”的字样，整篇论文仍按当前前置顺序排印。正式提交用学校现行签署表单替换样张。
- 在 `contents/cover-info.tex` 中填写本稿的 `studentid`、`cdepartment`、`authyear`、`authmonth`、`authphone`、`authemail`，对应学号、学院、毕业年、毕业月、联系电话、邮箱。毕业年月与题名页授位日期各自取值。所有信息缺省留空，签名、签字日期留给本人填写。盲审不写入身份资料，跳过声明。缓公开和涉密不使用公开样张。
- 正式归档使用 `document.submission: archive`，并确认 `declaration_version`。提供学校统一外封面和作者、导师已亲笔签署的声明 PDF。核对表单版本、签署内容和论文公开状态。

## 添加已有内容

`examples/components/` 里有可复制的填写底稿。把确实需要的文件复制到 `contents/` 后编辑，或在生成工程前放到工作副本的 `input/`。正文和空白示例分开管理。

| 文件 | 用途 |
| --- | --- |
| `denotation.tex` | 主要符号对照表，含目录条目。 |
| `abbreviate.tex` | 缩略语对照表，含目录条目。需要按缩写字母排序时，可用 `python tools/sort_abbreviations.py contents/abbreviate.tex abbreviate.sorted.tex`。 |
| `publications.tex` | 作者在攻读学位期间的论文目录 |
| `achievements.tex` | 作者在攻读学位期间取得的科研成果目录 |
| `projects.tex` | 作者在攻读学位期间参与的科研项目目录 |
| `thesis-code.tex` | 学位论文相关代码 |
| `dataset.tex` | 学位论文数据集 |
| `ack.tex` | 原稿致谢正文。模板生成致谢标题、页眉与目录条目。 |

两张对照表以参考模板 `main.pdf` 第 15、17 页的标题和首行位置为基准。两列默认从版心左缘和左缘右方 20 mm 起排。原稿需要更宽的词条列时，可使用现有的两个长度参数调整词条缩进和列宽。双面版按每页的版心左缘核对，条目沿用 20 pt 基线距。

## 附录

参考包的 `contents/appendix.tex` 与根目录 `main.pdf` 第 149–152 页对应。结构沿用该文件，正文与页脚采用以下统一设置，五个部件只写正文，不手填字母、章标题、节标题或目录条目。`\cquPrintAppendices` 按上表顺序读取实际存在的正文，自动跳过缺失、空白及纯注释文件。没有材料就不生成附录。参考文献之后只排一个“附录”章，致谢另起页。节标题和目录同步显示 A.、B. 等。各节的图、表、式、算法和代码清单从 A.1、B.1 等起编。标签按部件名生成，例如 `\ref{app:projects}`。

- 保留参考版的章标题、黑体小三节标题与条目缩进。全部分项的正文、编号、链接、清单、题注和表内文字均用五号（10.5 bp）。普通正文基线距 20 bp。研究生附录继承正文下边距 25 mm，页码为 Times New Roman 9 bp，基线距纸底 15 mm。论文按实际分组使用 `\circled{1}已发表论文` 等，各组独立用 `enumerate`，原稿作者加粗和著录信息逐条复核。科研成果与参与的项目分列。代码原稿只有说明和链接时按条排，链接另起一行。有源码时保留可编辑代码清单。
- 研究生论文的“附录”章标题与同页首个实际分项标题首行的文字基线距固定为 40 磅（40 bp）。缺项递补、仅有学位论文数据集时也适用。编译后按中文文字基线核对，不在原稿内容中插空段或手写间距。保留后续分项间距及数据集标题与表格整体分页规则。
- 前四类自然接排。数据集标题与整张表作为一个不可拆分的整体。按实际排版高度自动分页，当前页空间足够时接排，不足时整体移至下一页。单独出现时优先紧跟附录章标题。保留五号字及 20 磅行距，不通过压缩或缩放腾出空间。表单总高度超过一整页时报告错误并核对内容。换页后核对目录与书签指向及末页页码。
- 学位论文数据集强制使用重建的参考表单。`prepare` 和 `convert` 从 Word 附录的标准数据集表提取字段，不继承原表的字体、边框或尺寸。经复核的 `input/dataset.tex` 优先。字段无法识别、存在复杂对象或多个表时须逐项核对，手工按 `examples/components/dataset.tex` 写入。每行一个 `\cquDatasetField{字段名}{值}`，最后独立一行 `\cquReferenceDataset`。旧版定位线框、截图、空表和重复表单不允许用于数据集。不得照搬原稿的论文总页数，该字段自动引用编译后的末页编号。
- 表内固定五号（10.5 bp），中文字段名黑体、内容宋体，西文与数字 Times New Roman。按参考版 15 行合并网格，表宽等于版心，单元格居中，长字段自动换行。可在题名、关键词等字段中用 `\\` 指定自然断点。不得用缩放或缩小字号处理溢出。检查页边界和表单高度，过长且无断点的项目需人工核对。
- 其余附录表格字号统一五号，保留 Word 原稿中的字体、行高、对齐、边框、合并关系、列宽、内容及题注。使用 `cquoriginaltable`，不强制改为三线表。旧版逐字定位表格需重新生成，核对碰线和溢出，禁止缩字。
- 预检文件中的段落、表格序号从 0 起算。可在 `input/` 提供完整部件。自动转换普通表时，附录第 N 张表按全文从 1 起算，需先按原格式写入 `input/appendix-table-N.tex`。可从 Word 原生导出的同版 PDF 的单页黑线网格生成底稿，命令为 `python scripts/appendix_table.py 原稿.pdf 页号 左 上 右 下 input/appendix-table-N.tex`。页号从 1 开始，坐标为距页面左上角的 PDF 点。核验选区、字形、越界、题注和页数。无法自动还原时改用 `prepare` 逐项迁移。
- 双盲稿不收录任何附录，即使已经脱敏也省略。旧版 blind- 附录文件不再读取，双盲源包不得携带原稿附录。普通稿和归档稿读取无前缀文件。其他类型材料先确认归类，保留 `appendix.tex` 仅兼容已审核的其他补充材料，不将五类内容重复写入。原稿中没有的栏目不占位。

## 索引与编译

- 前置部分默认只生成中文图表索引，`latex.english_indexes` 设为 `false`。正文双语图题使用 `\bicaption`，双语表题使用 `\cqubicaption` 或模板的长表环境。
- `latex.equation_index: true` 生成重要算式索引。在需索引的带编号公式之后写 `\listeq{中文题名}[English title]`。同时打开英文索引时，已填写英文名的公式也进入英文算式索引。
- `latex.bibliography_style` 在 `gbt7714-numerical` 与 `cqunumerical` 中选择。`latex.print_mode` 支持 `auto`、`oneside` 和 `twoside`。用 `latexmk -xelatex main.tex` 或技能的编译阶段生成 PDF。

原版和本模板共用 CQUThesis 的定理、证明、参考文献和主要排版工具。这里接入的是可复用的结构、版式和选项。原论文的正文、实验图、引文库、署名题名页和签名扫描件保留在原包中。

来源见 [My-Doctoral-Dissertation](https://github.com/neardws/My-Doctoral-Dissertation)、[重庆大学研究生导师工作手册中的题名页分类](https://graduate.cqu.edu.cn/__local/7/2E/5E/59770DF02EF1859BBE07794A7CB_96E744CA_3143940.pdf#page=120)及[附录与送审说明](https://graduate.cqu.edu.cn/__local/7/2E/5E/59770DF02EF1859BBE07794A7CB_96E744CA_3143940.pdf#page=125)。
