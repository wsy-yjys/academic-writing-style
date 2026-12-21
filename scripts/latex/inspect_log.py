import re


def check(path,report):
    for n,line in enumerate(path.read_text(encoding='utf8',errors='replace').splitlines(),1):
        if re.search(r'^!|(?:Over|Under)full \\[hv]box|Missing character|Float too large|undefined|multiply defined|Rerun to get',line,re.I):
            report.issue(f'{path.name} 日志第{n}行',line,'编译信息待核实','结合最终构建和 PDF 判断是否影响排版或引用。')
