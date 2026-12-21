---
name: academic-writing-style
description: 用于撰写、润色、排版和审查学术及工程文档，包括开题报告、论文、申报书、调研及设计报告。支持 Word、WPS、LaTeX 和 Markdown，处理原稿继承、数据论证、图表、文献与交叉引用、编译排错及分页验收。
---

# 学术与工程文档写作

先确认任务范围、有效底稿、适用体例和目标输出。遵循用户明确要求及适用的正式规范，避免将其他项目的偏好、事实和工具配置移入当前项目。

## 先审核，后修改

审查、润色、排版或修复已有材料时，先读 [问题审核流程](references/quality/audit-report.md)。只读检查，列出五列待修改清单，等待用户明确确认。即使用户笼统要求优化或自动修复，也先提交清单。不得提前改稿、回写域、重新保存或覆盖原件。其余模块的修改和重新构建步骤仅在获批后适用。已明确批准同一清单的项目无需重复确认。新撰内容可按任务起草，发现额外问题仍须先列出待审。

对可访问的文件主动运行 [只读检查入口](scripts/audit.py)，按 [使用说明](README.md) 提供已有模板、日志或对应的导出 PDF。脚本只做静态分析，不执行文档、宏或构建脚本。缺少依赖或不支持时按模块人工复核，说明未验证范围。检查过程中不更新原文档。用户批准后仅处理指定项，保留旧稿并复查，新增问题另列。

修订或套用模板先读 [模板与原稿继承](references/formatting/template-inheritance.md)。各级标题、正文、图表与文献按角色继承实际格式，不预设字体、字号、级差、行距或固定配色。仅加载下列与任务有关的模块。

## 写作

- [学术语言与论证](references/writing/academic-language.md) 适用于撰写、润色和结构重组。
- [数据口径与证据](references/writing/evidence-and-data.md) 用于统计、实验、标准及结论审查。
- [文献引用与核验](references/writing/citations.md) 用于标注、条目和来源追溯。

## 排版

- [页面留白与分页建议](references/formatting/page-layout.md) 区分完全空白页与正文空白页。普通页只检查页底，按实际行距估算，优先建议扩写或缩写。
- [文字与断行](references/formatting/typography.md) 用于段落、标点、颜色和复合文本。
- [表格与表单](references/formatting/tables.md) 用于数据表、固定栏目及签字区。
- [插图与题注](references/formatting/figures.md) 用于制图、组图、图文对应及尺寸核验。

- [公式与标点](references/formatting/equations.md) 用于数学符号、式末句法、编号及公式引用。

## 平台

- 编辑 DOCX 先读 [DOCX 共用规范](references/platforms/docx/common.md)，再按目标软件选 [Microsoft Word](references/platforms/docx/word.md) 或 [WPS 文字](references/platforms/docx/wps.md)。跨软件交付分别验证。
- 编辑 LaTeX 读 [排版与引用](references/platforms/latex/formatting.md)，构建、排错或交付时加读 [编译与排错](references/platforms/latex/compilation.md)。
- 纯文本与 Markdown 沿用已有语法及渲染流程。纯文字润色无需加载无关平台模块。

## 检查与交付

- 增删章节、调整数字或图表时读 [全文一致性](references/quality/consistency.md)。
- 检查排版文件时读 [分页与渲染](references/quality/page-layout.md)。
- 整理版本、归档插图或导出文件时读 [交付与版本](references/quality/delivery.md)。
- 全面审查或交付前使用 [最终验收清单](references/quality/final-checklist.md)，说明未验证项。
