def check(page,lines,report):
    if not lines:
        report.notes.append(f'PDF 第{page}页未提取到文本，需目检图片、扫描件或留白。')
