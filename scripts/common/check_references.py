import re


def check(lines, report):
    entries = set()
    called = set()
    in_list = False
    for loc,text in lines:
        if re.fullmatch(r'(?:\d+[.、 ]*)?(参考文献|References|Bibliography)', text.strip(), re.I):
            in_list = True
        if in_list:
            m = re.match(r'\s*\[(\d+)\]',text)
            if m:
                if m[1] in entries:
                    report.issue(loc,text,'文末编号可能重复','核对条目及编号。')
                entries.add(m[1])
        else:
            called.update(re.findall(r'\[(\d+)\]',text))
    report.stats['numeric_refs'] = dict(entries=sorted(entries), cited=sorted(called))
    if entries:
        for n in sorted(called-entries):
            loc,text = next((a,b) for a,b in lines if '['+n+']' in b)
            report.issue(loc,text,f'未匹配到文献 [{n}]','核对编号、文献表及自动编号显示。')
    report.notes.append('文献初筛只识别独立标题后的方括号数字条目和单个数字引用。组合引用及自动编号需人工核对。')
