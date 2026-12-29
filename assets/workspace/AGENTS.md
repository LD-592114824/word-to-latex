# Word-to-LaTeX migration workspace

Never edit files in the workspace root, `backup/`, or `template/` in place. Read `migration_config.yaml` before running the pipeline. Use `scripts/run_pipeline.py`; it creates all derived files under `build/` and `output/`.

At the start, confirm the requested course-paper or thesis format, degree and track, and any applicable undergraduate numbering or review requirements. For graduate theses, confirm draft versus archive, disclosure category, approved forms and supervisor roles. Confirm Master of Arts or Master of Science for an academic master's thesis. Set `document.submission: archive` only for formal graduate submission with the university outer cover and signed declaration. The `prepare` stage creates a clean project. Fill cover fields, abstracts and applicable components in `output/project/`.

The copied template governs formatting. Preserve its effective layout settings, including heading spacing, line spacing, page geometry, and pagination. Let content paginate naturally. Do not override those settings to fit a chapter on one page, reduce the page count, or improve appearance. Apply requested formatting changes to the generated project only within the user's explicit scope.

Before delivery, confirm the rendered graduate PDF applies the 2023 formatting rules, including count from the abstract, duplex right-page chapter starts, bibliography links and one appendix chapter with lettered sections. Check the cover and declaration against the manuscript's submission profile. Report failed validation or compilation as failed.

## 正文图表就近排版与交付核验

- 同页上下相邻的两块独立图表共用一行固定空白（20 bp）。图接图、图接表、表接图和表接表都适用。两侧间距只计一次，页底对齐时不得拉伸或压缩这段空白。跨页时页末和页首不另补这行。同一组图内的分图、续图、表内行、题注和本体仍按各自规则排版。使用模板的相邻间距处理，禁止用空段或手写垂直间距补齐。编译后核对相邻对象的外框，表接图时从表格底线下缘量至下一图的图像框上缘。

- 原文自然段是移动边界。可正常跨页，严禁在段内、跨页的上下半段之间或引出句与其公式之间插入图片、表格、分图或题注。先比对原稿段落，不能用空行、\par、拆句或改文字伪造边界。图表前后各留一个空行，优先放在首次引用段末之后。单图用 figure[H]，组合图用 cqupairedfigure[H]，普通表用 cqutable[H]，跨页表用 cqulongtable。图表都应独立成块。保留原正文、段序、公式、图源、题注、编号与表格数据。
- 正文每章内部页从版心下缘到最下方可见内容最多留一行，研究生论文为 20 bp。其他格式的 line_bp 按该稿实际正文基线距配置。章末页允许自然留白，单页章按章末页处理。封面、前置页、文献、附录、空白背页、页眉、页脚和规定页边距不计入。按原图编译的最终 PDF 逐页验收，未舍入值超一行须复排。
- 从正文首次引用基线量到图像框或中文表题上缘。距离等于物理页差加纵向坐标差除以版心高度，每个对象和每排分图均须在 0 至 1.5 页内（含端点）。以图在正文中首次引用时所在的最深标题为界，图及其所有分图、续图与题注只能在该标题及其下级范围内的完整段落之间排放。二级标题 3.1 直属的图可进入 3.1.1 或 3.1.2，不能进入 3.2。三级标题 3.1.1 直属的图必须在下一个同级或更高层级标题之前排完，不得进入 3.1.2。按标题在页内的实际位置判断，后续引用不能改变归属。表格沿用原有同章规则。不得跨章、越过首引、改用后续引用、隔断标题与首段、插在段内或引出句与公式之间。同页相邻独立图表共用固定一行，跨页不补空行。
- 运行 compile 或 all。遇到章内页底超一行时，默认启用跨页联动试排。先从 PDF 实测段落行数、首引位置、图表与题注占高、页底余量，再向前回看同章已达标页，联合调整多幅图的宽度及图表所在的完整段落边界。允许多个调整合起来才见效。按整组方案编译，检查改动页、前后页和后续全部页面，禁止把留白转移到别页。
- 每级先生成跨页方案，再补试局部移动、调宽、同段首引的图表互换与组合图整排重分，保留同类编号顺序。每排共用整组首引，末排与唯一总图题同页。每次改进后重新测量。先满足段落完整性、首引和版心，再比较超一行页数和超额行数，最后比较总页数与总余量。估算仅用于筛选，原图全文编译通过才回写。
- 按原档、5%、10% 的顺序逐级试排。先在原档移动图表和等比调宽，达标即停。仍有非章末页超过一行时，先试 5%，最后才试 10%。仅对需要的图启用，逐图回退验证，保留满足要求的最小阈值。所有图源执行同一标准。阈值相对原边界计算，禁止叠加或改变原稿登记值。
- 原档中，2/3 版单图栏宽为 [120,140) mm，全版为 [140,150] mm，双列每幅为 [60,75] mm。5% 时依次为 [114,147]、[133,150]、[57,78.75] mm，10% 时为 [108,150]、[126,150]、[54,82.5] mm。双列间距固定 6 mm。单图和整排都不能超过 150 mm 和实际版心，等宽双列每幅始终至多 72 mm。不得将单图归入半版。
- 每个图像的实际显示宽度同时受原 Word 宽度 × (1 + 本图阈值) 限制。单图在栏内居中，登记上限低于栏宽时按上限排印。分图整组同比缩放并逐幅核验，续图沿用同一阈值。保留原比例、像素、矢量对象和原有裁切，不补白、不重采样。复核实际尺寸、有效 PPI、最小标注和线条。无法清晰辨认时回退并报告。图题、正文、表格、首引距离和小节边界均不适用此例外。
- 新转换的可移动 [H] 图表在环境首行保留 % cqu-auto 标记或自动标签 fig:auto-、tab:auto-。保留原稿登记图宽及首引锚点。尊重 locked 和人工固定位置，禁止全局解锁。遇到复杂结构或段落锚点不全时，退回局部试排并复核。
- 图题样式固定，禁止参与调页。中文、英文各自为连续自然段，按模板栏宽自动折行。单行居中，多行两端对齐、末行居中。图内已有 (a)、(b) 等标号时，说明随主图题连续排印。保留文字、标点、顺序和索引短题。不得按标号拆行、手动断行、逐行居中、局部装箱或改变字号、行距、题宽与图题间距。独立双列分图仍在各自图下排原分图题，保持原模板样式。
- 禁止通过调整字距减少留白。排版前先以模板默认的两端对齐和自然断行编译正文，固定正文和题注。不得为填页或缩页拉宽、压紧字距或词距，改变中西文间距，增减空格，手动换行，或用 \looseness（包括正负值）、\tolerance、\pretolerance、\emergencystretch、\mbox、\allowbreak 等改变段落行数或首引所在行。不得将相邻的两次引用捆绑调页。
- 仅优化图表在完整段落之间的位置、合规图宽、整排分图和表格。图表试排前后核对正文源码和同一段在 PDF 中的断行与相邻字间距。正文的字距和正常断行优先于一行留白目标。若仍超标，保留自然字距，列出超限页、实测余量和约束，标明复核稿。
- 公式、代码、数值与单位等按模板保留语义所需间距。修复真实越界时，先记录原日志、位置和原因，采取最小修正并复核，不得按页底空缺选取参数。自动检查仅覆盖常用写法，仍须查看成稿。
- 优先保持表格原行距。普通表先试安全的列宽组合，再试局部 19、18、17 bp 表内行距，保留字号、数据、表头和边框。不得拉伸正文行距、减小正文字号、改变页边距、插空段、负间距或拆段来达标。
- 复核 build/float_layout.md、float_layout.json、flow_candidates.json、whitespace_review.md。超标时继续检查邻近对象，扩展未测候选，必要时在副本中人工调节并重编译。不得把达到试排预算当作无解。原图重编译后复核目录、索引、图像、正文与段落标记。超一行、段内插图表、跨章、超距或缺引用的稿件保留复核记录，列明具体页码，不标作达标。
