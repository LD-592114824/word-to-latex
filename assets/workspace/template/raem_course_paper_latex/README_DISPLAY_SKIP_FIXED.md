# 显示公式上下间距固定化说明

本次在 `cquthesis.sty` 中将 `\abovedisplayskip`、`\belowdisplayskip`、`\abovedisplayshortskip`、`\belowdisplayshortskip` 从带 `plus/minus` 的弹性胶水改为固定 `5pt`。

原因：即使 normal/short display skip 数值相同，只要它们带有 `plus/minus` 伸缩量，TeX 在页面纵向对齐或分页调节时仍可能拉伸部分公式上下间距，导致例如公式 2.6 看起来比其它公式离上文更远。固定为非弹性长度后，所有显示公式与上下文之间的额外垂直间距更稳定。

后续写作规则：

1. 公式环境前后不要额外空行。
2. 相邻、编号不同且要求逐行居中的公式使用 `gather`。
3. 确实需要等号或关系符纵向对齐时才使用 `align`。
4. 不要在正文中手写 `\vspace` 调整公式间距，优先修改 `cquthesis.sty` 中的模板参数。
