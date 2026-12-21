def match(lines, pdf, report, platform):
    report.notes.append(f'{platform} 按用户提供的导出 PDF 检查，未启动应用。仅将唯一、整行完全相符的摘录作为可能位置。')
    lookup = {}
    for where,text in pdf:
        lookup[text] = where if text not in lookup else None
    counts = {}
    for _,text in lines:
        counts[text] = counts.get(text,0)+1
    for row in report.rows:
        t = row[2]
        if '正文XML' in row[1] and lookup.get(t) and counts.get(t)==1:
            row[1] += '，可能对应'+lookup[t]
