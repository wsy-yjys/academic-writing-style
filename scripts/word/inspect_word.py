from common.native_export import match


def check(lines, pdf, report):
    match(lines,pdf,report,'Word')
    report.notes.append('Word 另核对导航、目录、节间页码与域刷新结果。')
