import re
from common.check_equations import numbers
from .inspect_labels import check
from common.check_equations import check as equation


def read(path,report,english):
    src = path.read_text(encoding='utf-8-sig')
    clean = re.sub(r'\\begin\{(verbatim\*?|lstlisting|minted|comment)\}.*?\\end\{\1\}',
                   lambda m:'\n'*m[0].count('\n'), src, flags=re.S)
    clean = re.sub(r'(?<!\\)%[^\n]*','',clean)
    loc = lambda n:f'{path.name} 源码第{n}行（PDF 页未核实）'
    lines = [(loc(i),s) for i,s in enumerate(clean.splitlines(),1)]
    check(lines,report)
    pattern = r'\\begin\{(equation\*?|align\*?|gather\*?|multline\*?)\}(.*?)\\end\{\1\}|\\\[(.*?)\\\]'
    tags = []
    count = 0
    for m in re.finditer(pattern,clean,re.S):
        count += 1
        body = m[2] or m[3] or ''
        tail = clean[m.end():].lstrip()
        if tail[:1] in (',','.','，','。'):
            body += tail[0]
            tail = tail[1:]
        here = loc(clean.count('\n',0,m.start())+1)
        for tag in re.findall(r'\\tag\*?\{(\d+(?:[.-]\d+)*)\}',body):
            tags.append((here,body,tag))
        if re.search(r'\\mathit\{(?:sin|cos|log|exp|lim)\}',body):
            report.issue(here,body,'函数名称显式设为斜体','核对函数含义后考虑使用相应数学命令。')
        equation(report,here,body,tail,english)
    numbers(report,tags)
    report.stats['display_math'] = count
    report.notes.append('只读取指定 UTF-8 源文件，不编译、不展开宏或子文件。显示公式仅检查常用环境末尾，跨文件引用待核实。')
