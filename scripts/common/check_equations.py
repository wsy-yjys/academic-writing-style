import re


def check(report, loc, body, tail, english):
    if not english:
        return
    # Check the visible end, not the automatic number or source label.
    end = re.sub(r'\\(?:label|tag)\*?\{[^{}]*\}', '',body)
    end = re.sub(r'\s*[（(]\d+(?:[.-]\d+)*[）)]\s*$', '',end).strip()
    if not end:
        return
    if end.endswith(('，','。')):
        report.issue(loc,body,'式末出现全角标点','核对句法，按指定体例改用英文逗号或句号。')
    elif not end.endswith((',', '.', ';', ':', '!', '?')):
        report.issue(loc,body,'未识别到式末标点','核对上下文，句意未完时考虑英文逗号，句末考虑英文句号。')
    elif end.endswith('.') and re.match(r'\s*(其中|式中|where\b)',tail,re.I):
        report.issue(loc,body,'句号后紧接解释语','若解释属于同一句，考虑英文逗号。')


def numbers(report, entries):
    """Screen only comparable explicit numeric tags, not implicit counters."""
    seen = set()
    prev = {}
    for loc,text,number in entries:
        parts = re.split(r'[.-]',number)
        prefix = tuple(parts[:-1])
        n = int(parts[-1])
        if number in seen:
            report.issue(loc,text,'显式公式编号可能重复 '+number,'核对分章重置与编号域。')
        elif prefix in prev and n != prev[prefix]+1:
            report.issue(loc,text,'显式公式编号可能不连续 '+number,'核对中间自动编号、子编号与章节边界。')
        seen.add(number)
        prev[prefix] = n
    report.stats['explicit_math_numbers'] = len(entries)
