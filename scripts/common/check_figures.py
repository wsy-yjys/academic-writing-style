import re


def check(lines, report):
    seen = set()
    for loc,text in lines:
        m = re.match(r'^\s*(图|表)\s*(\d+(?:[-.－–]\d+)*)(?=\s|　)',text)
        if m:
            key = m[1]+m[2]
            if key in seen:
                report.issue(loc,text,key+' 疑似重复','核对题注、跨页续表及正文中的同名引用。')
            seen.add(key)
    report.stats['caption_candidates'] = sorted(seen)
    report.notes.append('图表仅筛查行首带数字和空格的中文题注，图表顺序与正文对应需复核。')
