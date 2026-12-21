from common.native_export import match


def check(lines, pdf, report):
    match(lines,pdf,report,'WPS')
    report.notes.append('WPS 另核对字体替换、跨页表头、边框及公式兼容性。')
