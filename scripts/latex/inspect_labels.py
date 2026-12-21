import re
from collections import defaultdict


def check(lines, report):
    labels = defaultdict(list)
    refs = []
    for loc,line in lines:
        for kind,keys in re.findall(r'\\(label|ref|eqref|pageref|autoref|cref|Cref)\*?\{([^{}]+)\}',line):
            for key in keys.split(','):
                if kind=='label':
                    labels[key].append((loc,line))
                else:
                    refs.append((key.strip(),loc,line))
    for key,values in labels.items():
        for loc,line in values[1:]:
            report.issue(loc,line,'重复标签 '+key,'区分标签并同步核对引用。')
    for key,loc,line in refs:
        if key not in labels:
            report.issue(loc,line,'本文件未找到目标 '+key,'检查其他章节或外部标签定义后再决定。')
