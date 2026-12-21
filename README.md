# academic-writing-style

适用于学术写作、格式核对与交付检查。对已有稿件先只读检查，提交问题清单，等用户批准后才可由 Agent 在新副本处理指定项。脚本本身不修复、不联网、不启动编辑器、不执行文档中的宏或 TeX 命令。

## 快速开始

把下面三段指令分次发给你的 Agent。首次使用先安装，已安装可直接从第 2 步开始。

### 1. 让 Agent 安装并验证

```text
请帮我安装这个 Skill
https://github.com/wsy-yjys/academic-writing-style

请识别当前 Agent 支持的技能目录，下载 main 分支的完整内容，
安装到名为 academic-writing-style 的文件夹，确保 SKILL.md 位于该文件夹根目录。
如已有同名技能，请先检查版本并保留本地改动。
请在独立 Python 环境中安装 scripts/requirements.txt 中的依赖，
运行 scripts/test_audit.py，告诉我安装位置、测试结果和调用方法。
如果需要重新加载技能，或当前环境缺少权限，请说明还需哪些操作。
```

### 2. 让 Agent 只读审核论文

附上原稿、可用的格式规范或模板。需要核对分页时，请一并提供同一版本的 PDF。

```text
请使用 academic-writing-style 只读审核我提供的论文。
先从原材料中提取格式要求，再检查学术表达、排版、图表、公式、参考文献和分页。
请按“编号、具体位置、原文内容、当前问题、修改建议”列出待审核清单。
尽量定位到页、段、行或表格单元格，无法核实的内容请标明。
等我确认后再修改，不要改动原稿。
```

### 3. 确认要修改的项目

收到清单后，将示例编号替换为你同意修改的编号。

```text
仅批准本轮清单中的 F01、F03、F05。请保留原稿，在新副本中修改。
完成后复查这些项目和受影响的分页，按编号说明结果。
新发现的问题请单独列出，等我确认。
```

## 手动安装与分享

复制整个 academic-writing-style 文件夹，保留 SKILL.md、references 和 scripts 的相对目录。可在技能仓库根目录运行 `git archive --format=zip --prefix=academic-writing-style/ -o ../academic-writing-style.zip HEAD` 打包已提交文件。无需分享 .git、虚拟环境、论文和审核报告。

解压至接收方 Agent 支持的技能目录，确保只有一层同名目录。按宿主要求重新加载技能，确认技能列表中出现 academic-writing-style。若没有自动发现能力，可显式要求 Agent 先读 SKILL.md。

技能需要宿主允许读取文件和执行脚本。安装不会启动后台监控，也无法保证所有 Agent 自动调用。无法运行脚本时，可按规范人工审查并说明限制。

## 环境

以下命令在技能根目录执行。使用 Python 3.10 或以上。DOCX、TeX、日志初筛仅用标准库。检查 PDF 或运行测试需要 PyMuPDF。建议使用独立环境。

Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r scripts/requirements.txt
.\.venv\Scripts\python.exe -B scripts/test_audit.py
```

macOS 或 Linux

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r scripts/requirements.txt
.venv/bin/python -B scripts/test_audit.py
```

下面的 python 指已激活环境的解释器，或直接替换为上面的解释器路径。将示例文件名替换为实际路径。支持带空格和中文的路径。

## 只读检查示例

```sh
python -B scripts/audit.py "原稿.docx" --template "范例.docx"
python -B scripts/audit.py "原稿.docx" --platform wps --pdf "原稿.pdf" --english-math -o "初审.md"
python -B scripts/audit.py "原稿.docx" --platform word --pdf "导出.pdf" -o "检查.json"
python -B scripts/audit.py "main.tex" --log "main.log" --pdf "main.pdf" --english-math
python -B scripts/audit.py "main.log"
python -B scripts/audit.py "终稿.pdf"
```

- 默认向标准输出写 UTF-8 Markdown。-o 只允许新建 .md 或 .json，拒绝覆盖。JSON 另含样式统计、PDF 字体及页数等可用信息。成功退出表示检查运行完毕，不代表没有问题。读取失败、输出冲突或参数错误时返回 2。
- --template 仅对照 DOCX 中同名样式样本的多数属性。表格按物理表序、表头或行区、每行格数及格序分组，布局不同需人工匹配，主要取段落继承链及首个直接文本运行。其他格式规范由 Agent 阅读并按原材料提取。没有模板时只标记稿内明显差异。
- --platform 表示已有 PDF 的导出来源，需同时传 --pdf。Word、WPS 共用 DOCX 解析和导出文本比对。脚本不验证导出来源，仅将两边唯一且完全相同的单行标记为可能位置。没有 PDF 时不推测页码。
- --english-math 仅在采用英文式末标点时启用。按上下文人工区分英文逗号和句号。显式编号、少量函数名及常用独立公式可初筛，行内公式、矩阵、复杂标签和上下标需目检。
- DOCX 仅读取常见 Transitional 格式正文及样式。旧 .doc 请提供另存的副本。LaTeX 按指定 UTF-8 文件检查，未展开宏、子文件及文献库。PDF 提取文本及属性，并渲染灰度预览检查留白，无 OCR。未提供目标引擎输出时，不能确认排版一致。
- 不要将自动候选当作违规结论。复查正文含义、实际显示、文献原文及跨文件引用。详见 [问题审核流程](references/quality/audit-report.md)。报告含本地路径和摘录，分享前检查敏感信息。

## 审核示例

用户可回复“仅批准 F01、F03”。批准只适用于同一份清单及对应稿本，其他项目继续待审。修改后重新检查并关联原编号，新问题重新确认。

## PDF 大面积留白检查

提供 PDF 时自动初筛，只输出问题及建议。默认排除页顶、页底各 10% 和左右各 6%，按剩余检查区高度计算连续低墨迹带。页底达到 25%、页首或页中达到 20% 即列为候选。整区近空单独提示。阈值是可调整的经验值，具体以原材料和模板为准。

```sh
python -B scripts/audit.py "终稿.pdf" -o "留白初审.md"
python -B scripts/audit.py "终稿.pdf" --top-margin 12 --bottom-margin 10 --bottom-gap 25 --inner-gap 20 --allow-whitespace 1 2 -o "复核.json"
```

参数中的百分数只填数字。第二条示例仅适用于已经确认物理第 1、2 页为设计留白的情况。豁免仅过滤这些页面的留白候选，JSON 的 statistics.whitespace 仍保留命中范围。用页顶位置百分比定位，结合 [判定与调整顺序](references/formatting/page-layout.md) 人工复核。

脚本检测灰度预览中横贯检查区、深色像素很少的连续行，包含文字、图片和矢量图形，不计批注。浅色内容、扫描噪点、水印、表格线、双栏中的单栏空档及页边距差异可能造成误报或漏报。章末、签字栏和图版等应结合相邻页判断。只有 DOCX 或 TeX 时无法确定最终分页。检查后等待用户确认，脚本不修复。
