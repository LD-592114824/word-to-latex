# 数字与单位不换行模板化说明

本次在 `cquthesis.sty` 中新增了以下命令：

```latex
\cquqty{数值}{单位}
\cqunumunit{数值}{单位}
\cquqtyraw{数值}{单位源码}
```

推荐使用 `\cquqty{0.15}{m}` 代替普通文本 `0.15 m`。该命令会把数字、单位和二者之间的空格放入同一个不可断行盒子中，防止 PDF 中出现数字和单位分离换行。

示例：

```latex
峰值高度约为 \cquqty{0.15}{m}，点云噪声约为 \cquqty{0.01}{m}。
实验区域大小为 \cquqty{2}{m}$	imes$\cquqty{2}{m}。
方差阈值为 \cquqty{0.0005}{m^2}。
```

同时已更新：

- `TEMPLATE_CALLING_GUIDE.txt`
- `WORD_TO_LATEX_MIGRATION_PROMPT.txt`

以后进行 Word 到 LaTeX 迁移时，应要求 ChatGPT 将正文中的所有“数字 + 单位”组合转换为 `\cquqty{数值}{单位}`。
