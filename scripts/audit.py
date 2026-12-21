"""Read-only academic document screening. No editor or build subprocesses."""
import argparse
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from common.generate_report import Report


def audit(a):
    src = a.input
    ext = src.suffix.lower()
    if ext not in ('.docx','.pdf','.tex','.log'):
        raise ValueError('仅支持 .docx .pdf .tex .log')
    if (a.template or a.platform) and ext!='.docx':
        raise ValueError('--template 与 --platform 仅适用于 DOCX')
    if a.platform and not a.pdf:
        raise ValueError('请用 --pdf 提供该软件导出的 PDF，或省略 --platform 做静态分析')
    if a.template and a.template.suffix.lower()!='.docx':
        raise ValueError('模板应为 DOCX')
    if a.log and ext!='.tex':
        raise ValueError('--log 仅用于 TeX')
    if a.pdf and ext not in ('.docx','.tex'):
        raise ValueError('--pdf 仅用于源稿')
    report = Report([src,a.pdf,a.template,a.log])
    lines = []
    if ext=='.docx':
        from docx.inspect_paragraphs import read
        from common.compare_styles import compare
        lines,items = read(src,report,a.english_math)
        compare(items,report,read(a.template)[1] if a.template else None)
    if ext=='.tex':
        from latex.inspect_source import read
        read(src,report,a.english_math)
    if ext=='.log' or a.log:
        from latex.inspect_log import check
        check(a.log or src,report)
    if ext in ('.docx','.tex'):
        report.notes.append(('启用英文式末标点候选筛查。' if a.english_math else '未启用英文式末标点规则。')+
                            '显式编号和少量函数斜体仅初筛，自动编号、变量释义和标点句法仍需复核。')
    if lines:
        textual(lines, report)
    if ext=='.pdf' or a.pdf:
        from pdf.inspect_layout import read
        pdf = read(a.pdf or src, report, a)
        if not lines:
            textual(pdf,report)
        if a.platform:
            if a.platform=='word':
                from word.inspect_word import check
            else:
                from wps.inspect_wps import check
            check(lines,pdf,report)
    else:
        report.notes.append('未提供 PDF，实际分页及渲染未核实。')
    return report


def textual(lines,report):
    from common.check_references import check
    from common.check_figures import check as figures
    check(lines,report)
    figures(lines,report)


def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('input',type=Path)
    parser.add_argument('--template',type=Path,help='DOCX comparison sample')
    parser.add_argument('--pdf',type=Path,help='existing PDF export')
    parser.add_argument('--platform',choices=['word','wps'],help='origin of supplied PDF')
    parser.add_argument('--log',type=Path,help='existing TeX log')
    parser.add_argument('--english-math',action='store_true',help='screen English display math punctuation')
    parser.add_argument('-o','--output',type=Path,help='new .md or .json only, default stdout')
    parser.add_argument('--bottom-gap',type=float,default=25,help='bottom blank band threshold in percent')
    parser.add_argument('--inner-gap',type=float,default=20,help='top/interior blank band threshold in percent')
    parser.add_argument('--top-margin',type=float,default=10,help='ignore top percent of PDF height')
    parser.add_argument('--bottom-margin',type=float,default=10,help='ignore bottom percent of PDF height')
    parser.add_argument('--allow-whitespace',type=int,nargs='+',default=[],metavar='PAGE',
                        help='known intentional whitespace pages, 1-based')
    a = parser.parse_args()
    if not all(0 < v <= 100 for v in (a.bottom_gap,a.inner_gap)):
        parser.error('留白阈值须大于 0 且不超过 100')
    if not (0 <= a.top_margin < 100 and 0 <= a.bottom_margin < 100
            and a.top_margin+a.bottom_margin < 100):
        parser.error('上下排除比例必须非负且合计小于 100')
    if a.allow_whitespace and not (a.pdf or a.input.suffix.lower()=='.pdf'):
        parser.error('留白豁免需提供 PDF')
    out = a.output
    if out and (out.suffix.lower() not in ('.md','.json') or ':' in str(out)[len(out.drive):]):
        parser.error('输出仅限新的 .md 或 .json 文件')
    try:
        result = audit(a).render(bool(out and out.suffix.lower()=='.json'))
        if out:
            with out.open('x',encoding='utf8') as f:
                f.write(result+'\n')
        else:
            sys.stdout.reconfigure(encoding='utf8')
            print(result)
    except Exception as exc:
        parser.exit(2,f'未完成核验 ({type(exc).__name__}) {exc}\n')


if __name__=='__main__':
    main()
