> 当前新稿按 [自适应公式行距](README_EQUATION_SPACING.md) 排版。下文记录历史模板兼容设置。

# 公式单倍行距与全文 20 pt 行距修正说明

本版从用户最新上传的 `磁流变阻尼器论文_LaTeX工程_公式间距修正版(1)(1).zip` 出发修改。

## 根因说明

LaTeX 源码中的空行表示“结束段落”，不是普通换行。若在正文与 `equation` / `align` 等显示公式环境之间保留空行，LaTeX 会先结束上一段，再进入显示公式环境；这样会叠加段落处理和显示公式上下间距，因此公式会显得距离上文过远。

相邻两条公式若写成两个连续的独立 `equation` 环境，每个环境都会有自己的显示公式上下间距，两条公式之间会叠加 `\belowdisplayskip + \abovedisplayskip`。因此，逻辑上连续的一组公式应优先写在同一个 `align` 环境中，并为每一行保留单独的 `\label`。

## 本版修改

1. 在 `cquthesis.sty` 中新增 `\cquformulabaselineskip=14.4pt` 和 `\cquformulalinespacing`，使显示公式环境内部采用接近 Word 默认单倍行距的 `12pt / 14.4pt`。
2. 正文、摘要、题注、表格、主要符号表、缩略语表等仍保留 `\cquunifiedbaselineskip=20pt`。
3. 将 `\abovedisplayskip`、`\belowdisplayskip`、`\abovedisplayshortskip`、`\belowdisplayshortskip` 和 `\jot` 统一置为 `0pt`，避免公式环境额外放大行距。
4. 将 `cquthesis.cls` 中原有 `\parskip=0.1\baselineskip` 改为 `0pt`，避免源码空行额外制造段落间距。
5. 删除正文与显示公式环境之间不必要的空行。
6. 将连续相关的两条独立 `equation` 公式合并为一个 `align` 环境，仍保留每行独立公式编号和引用标签。

## 后续写作规则

- 不要在正文句子和紧随其后的显示公式之间空一行。
- 连续推导且各行独立编号时可用 `align`。单条等式续行用 `equation + aligned[b]`，整体居中且编号与末行同高。方程组共用一个编号时用 `equation + aligned[c]`，编号居于整组右侧中部。
- 若某公式确实独立成段，可仍使用 `equation`，但不要额外用空行或 `\vspace` 人为调整。
- 正文行距如需修改，只改 `\cquunifiedbaselineskip`；公式行距如需修改，只改 `\cquformulabaselineskip`。
