"""Detect broad horizontal gaps in a bounded grayscale preview, without OCR."""
from itertools import groupby


def check(page, lines, report, options):
    import pymupdf
    n = page.number + 1
    if not lines:
        report.notes.append(f'PDF 第{n}页未提取到文本，需目检图片、扫描件或留白。')
    # Limit preview size even for unusually large media boxes.
    zoom = min(1.25, 1400 / max(page.rect.width, page.rect.height))
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom),
                          colorspace=pymupdf.csGRAY, alpha=False, annots=False)
    w, h = pix.width, pix.height
    x = int(w * .06)
    start = round(h * options.top_margin / 100)
    end = h - round(h * options.bottom_margin / 100)
    if end <= start or w < 10:
        report.notes.append(f'PDF 第{n}页尺寸过小，未检查留白。')
        return
    # Sparse vertical rules and scanner specks should not fill a row.
    samples = pix.samples
    dark = bytes(int(i < 236) for i in range(256))
    threshold = max(3, round((w-2*x)*.008))
    blank = (samples[y*w+x:(y+1)*w-x].translate(dark).count(1) < threshold
             for y in range(start,end))
    data = dict(page=n, gaps=[], exempt=n in options.allow_whitespace)
    report.stats.setdefault('whitespace',[]).append(data)
    pos = start
    for empty, group in groupby(blank):
        first = pos
        pos += sum(1 for _ in group)
        if not empty:
            continue
        fraction = (pos-first)*100/(end-start)
        if first==start and pos==end:
            zone,limit = '整页检查区',0
            advice = '核对单双页起章、预留页及扫描内容，再检查多余分节或分页。'
        elif pos==end:
            zone,limit = '页底',options.bottom_gap
            advice = '先核对章末和签字预留，再查下页首个图表、段落绑定和分页符。'
        elif first==start:
            zone,limit = '页首',options.inner_gap
            advice = '先核对封面或章首页设计，再查段前距、空段和浮动页。'
        else:
            zone,limit = '页中',options.inner_gap
            advice = '先核对图表或表单内部留白，再查空段、段距、固定行高和对象环绕。'
        if fraction < limit:
            continue
        area = f'距页顶 {100*first/h:.1f}%–{100*pos/h:.1f}%'
        data['gaps'].append(dict(zone=zone, start_pct=round(100*first/h,2),
                                 end_pct=round(100*pos/h,2), height_pct=round(fraction,2)))
        if not data['exempt']:
            report.issue(f'PDF 第{n}页{zone}（{area}）','〔空白候选区，无可靠原文摘录〕',
                         f'连续低墨迹带约占检查区高度 {fraction:.1f}%，待核实',advice)
