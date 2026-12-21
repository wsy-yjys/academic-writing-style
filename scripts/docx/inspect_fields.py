import re
from .inspect_styles import W


def check(root,lines,report):
    names = {b.get(W+'name') for b in root.iter(W+'bookmarkStart')}
    for i,p in enumerate(root.iter(W+'p')):
        codes = [''.join(n.text or '' for n in p.iter(W+'instrText'))]
        codes.extend(f.get(W+'instr','') for f in p.iter(W+'fldSimple'))
        for code in codes:
            for key in re.findall(r'\b(?:REF|PAGEREF|NOTEREF)\s+"?([\w.-]+)',code,re.I):
                if key not in names:
                    report.issue(lines[i][0],lines[i][1] or code,'正文中未找到书签 '+key,
                                 '核对目标范围与书签，获批后再刷新域。')
