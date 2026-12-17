# 插图宽度与分图对齐

以下是 150 mm 正文版心采用的模板参数。2/3 版总宽为 120 mm 至不足 140 mm，正文全版总宽为 140–150 mm。正文全版是此模板的档位。单图结合 Word 中的显示尺寸、版心占比和印刷可读性选宽。

半版只作左右并排。每幅宽 60–75 mm，图间距固定 6 mm，整排宽不超过 150 mm 和当前版心宽度。单图不计入偶数配对。同一主图号下的分图总数必须为偶数，续图一起计算。每排左右等高，各排总宽一致，外边缘对齐。全组原图比例相同则排出的图框宽、高分别相等。原图比例不同时，按每排两张原图的宽高比分配左右图宽。同一列边缘在任意两排之间最多相差 0.10 mm，合并计算续图，比较全组最大和最小位置。在允许的图宽内无法达到容差时，请作者重新构图。

只按一个尺寸等比缩放。保留原图资源和 Word 已定义的裁切、方向、分图次序。改变原图宽高比、另行裁切或填充以规避约束，需要作者明确同意。奇数分图、比例或参数冲突、整组无法满足版式时，列图号、原始分图数和具体约束，要求作者重新构图。单个 Word 图片对象即使内部已经拼有多个画面或标有 (a)、(b)，也作为一张单图，保持其内部构图和比例，只缩放整体。偶数检查只统计共用图号且能独立排版的图片对象，续图合计。使用 Word 页面和图题交叉核对图组、浮动对象和续图。

## 图片保真

宽度档位用于选择栏位。含有位图的单图如果比最小栏宽窄，保留 Word 原图宽度，原样居中，无需增补白边。配对图仍需保持等高和列边缘一致。每个独立图源用以下方式登记实际显示宽度，例如原图宽 93 mm。

    \cquFigureSourceWidth{word_image9.jpg}{93mm}
    \cqufigureimage{medium}{120mm}{word_image9.jpg}

1. 预检查看实际嵌入关系、源文件、兼容预览、原始宽高和 Word 显示尺寸。纯矢量图没有固定 PPI。位图横向有效 PPI 等于实际水平像素数乘以 25.4 再除以实际印刷宽度（mm）。纵向按高度计算，需考虑原有裁切和方向。文档内的 DPI 标签和整页预览均不能替代此核验。
2. PNG、JPEG 等直接从 DOCX 复制，不改变分辨率、透明度或编码。存在 svgBlip 时优先使用 SVG。自动转换要求把独立矢量 PDF 放入工作区的 input/vector，例如 word/media/image2.svg 对应 input/vector/word_image2.svg.pdf。保留全部绘制路径和原始嵌入图像，确保独立页面没有其他稿件内容。不得用兼容 PNG 或经降采样的 Word 导出图替代。手工排版也使用相同插图宏。原始矢量文件随源码保存，涉及盲审时另行核查隐私。
3. cqufigureimage、cqufigurepairrow 记录 main.cquimg 和 PDF 图形定位点，供 python scripts/image_fidelity.py . 核验。核验比较位图像素或 JPEG 编码流、透明度、是否存在实际矢量绘制和混合图中的图像对象，检测缺图、多图和放大。检查结果见 build/image_fidelity.md 及 JSON。需按原稿图序录入模板。含外链、特殊掩膜、重复引用、裁切或非常规图元时可能需要按实际图源补充比对逻辑，禁止用跳过检查或导出截图替代。
4. 自动检查无法证明每条曲线的几何、字体、颜色和叠放都一致。还须逐图核查实际尺寸和放大细节。原图本身低分辨率时需报告限制，不能通过修改 DPI 标签或插值声称达到更高图像质量。

预检生成 figure_layout_preflight.json 和 figure_layout_preflight.md。生成论文使用下列接口，按原稿选定图宽、两列参考宽度、每排共同高度和原有分图题。两列参考宽度取各列最窄和最宽值的中点。编译按实际图宽放置图片，记录各列内外边缘的位置，比较全组最大和最小位置。资料来源可在总图题或图例下独立排一行。插图索引只用中文主图题。

~~~latex
\begin{figure}[htbp]
\cqufigureimage{medium}{132mm}{model.pdf}
\cqufigurecaption{模型框图}{模型框图}{Model diagram}
\label{fig:model}
\end{figure}

% 以下示例需要宽高比分别为 72:40 和 60:40 的两张源图。
\begin{cqupairedfigure}[htbp]{72mm}{60mm}
\cqufigurepairrow{40mm}{left.png}{(a) 左分图}{right.png}{(b) 右分图}
\cqufigurecaption{对比结果}{对比结果}{Comparison results}
\label{fig:comparison}
\end{cqupairedfigure}
~~~

多行在同一个 cqupairedfigure 中再写一行 cqufigurepairrow。分页时按完整行断开，续段复用同一对列参考宽度，在环境开头使用 \cquContinuePairedFigure，沿用总图号和连续的分图标号。分图题末行到中文总图题首行、中文总图题末行到英文总图题首行，沿用模板统一基线距。

仅需复核 PDF 时，可在导言区明确启用 \cquEnableFigureReviewDraft，为未通过的组保留原图并用 \cqufigureredesignnote{原图号}{原因} 标识。正式工程应消除待重构标记。旧稿的 cqusubfigpair 等命令用于兼容，当前转换使用带约束的接口。