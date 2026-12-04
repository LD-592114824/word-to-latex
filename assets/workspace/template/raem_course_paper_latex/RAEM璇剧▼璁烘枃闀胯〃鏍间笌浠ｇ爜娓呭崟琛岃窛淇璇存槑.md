# RAEM 课程论文长表格与代码清单行距修复说明

本次根据反馈完成以下修复：

1. 代码清单标题附近行距统一为 20 pt：
   - `cquthesis.sty` 中 `lstlisting` caption 的 `belowskip` 已改为 `\cquunifiedbaselineskip`；
   - `cqulonglisting` 的标题前后间距和标题到代码区距离同步改为 `\cquunifiedbaselineskip`；
   - 代码清单题注仍保持与表格一致的双语标题格式。

2. 表 3.2 改为真正的跨页长表格：
   - 删除此前的 `cquheretable + cqucontinuedtable` 人工分段策略；
   - 改用单个 `cqulongtable`，让模板在跨页时自动显示“续表 3.2”和重复表头；
   - 编译后已渲染检查表格跨页页面，确认续表由同一个长表格自动生成。

3. 更新迁移提示词：
   - 后续遇到长表格时，编译后必须渲染 PDF 页面做视觉检查；
   - 若视觉确认跨页，应采用单个 `cqulongtable` 的自动续表机制，不再手工拆成两个表格。
