"""Screen visible blank pages and trailing space only. All distances are in points."""
from collections import Counter, defaultdict
from statistics import median


def spacing_samples(blocks, top, bottom):
    """Use baselines of substantial horizontal lines with similar left edge and type size."""
    rows = defaultdict(list)
    for block in blocks:
        for line in block.get('lines', []):
            if line['dir'][0] < .99:
                continue
            spans = [s for s in line['spans'] if s['text'].strip()]
            if not spans:
                continue
            s = max(spans, key=lambda t: len(t['text'].strip()))
            x, y = s['origin']
            size = s['size']
            width = line['bbox'][2] - line['bbox'][0]
            if size <= 0 or not top <= y < bottom or width < 6 * size:
                continue
            if sum(len(t['text'].strip()) for t in spans) < 6:
                continue
            rows[round(size*2)/2].append((y,x))
    samples = []
    for size, positions in rows.items():
        positions.sort()
        for (a,left),(b,right) in zip(positions,positions[1:]):
            dy = b-a
            if abs(left-right) <= 2.5*size and .95*size <= dy <= 3*size:
                samples.append(dy)
    return samples


def estimate(samples):
    if len(samples) < 3:
        return None
    mode = Counter(round(x) for x in samples).most_common(1)[0][0]
    group = [x for x in samples if abs(x-mode) <= .8]
    if len(group) < 3 or len(group)*2 <= len(samples):
        return None
    return round(median(group), 3)


def measure(page, blocks, options):
    import pymupdf
    rect = page.rect
    zoom = min(1.5, 1800 / max(rect.width, rect.height))
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom,zoom),
                          colorspace=pymupdf.csGRAY, alpha=False, annots=True)
    w,h = pix.width, pix.height
    buf = pix.samples
    start = round(h*options.top_margin/100)
    stop = h-round(h*options.bottom_margin/100)
    side = int(w*.06)
    samples = [] if page.rotation else spacing_samples(
        blocks,rect.height*start/h,rect.height*stop/h)
    info = dict(page=page.number+1, exempt=page.number+1 in options.allow_whitespace,
                gaps=[], kind='正文页', spacing_samples=len(samples))
    if buf.count(255)==len(buf):
        info['kind'] = '完全空白页'
    elif stop <= start or w < 10:
        info['kind'] = '检查区无效'
    else:
        white = bytes([255])*(w-2*side)
        for y in range(stop-1,start-1,-1):
            if buf[y*w+side:(y+1)*w-side] != white:
                info['bottom_pt'] = round((stop-y-1)*rect.height/h,3)
                info['bottom_start_pct'] = round(100*(y+1)/h,2)
                break
        else:
            info['kind'] = '正文空白页'
    return info,samples,(round(rect.width),round(rect.height))


def finish(measures, report, options):
    pool = defaultdict(list)
    for info,samples,shape in measures:
        if not info['exempt'] and info['kind']=='正文页':
            pool[shape].extend(samples)
    fallback = {k:estimate(v) for k,v in pool.items()}
    report.stats['whitespace'] = [m[0] for m in measures]
    for info,samples,shape in measures:
        n,kind = info['page'],info['kind']
        where = f'PDF 第{n}页'
        if kind=='检查区无效':
            report.notes.append(where+'检查区无效，需复核边距。')
            continue
        if kind!='正文页':
            advice = ('核对单双页起章及有意插页，再查多余分页或分节。' if kind=='完全空白页'
                      else '核对页眉、页码及检查区边界，再查正文是否整体移页。')
            info['gaps'].append(dict(zone=kind))
            if not info['exempt']:
                report.issue(where,'〔检查区域内无可见正文〕','疑似'+kind,advice)
            continue
        spacing = options.line_spacing_pt
        source = '指定'
        if spacing is None:
            spacing = estimate(samples)
            source = '本页基线'
        if spacing is None:
            spacing = fallback.get(shape)
            source = '同尺寸页面基线'
        if spacing is None:
            info['status'] = '行距未核实'
            if not info['exempt']:
                report.notes.append(f"{where}页底约 {info['bottom_pt']:g} pt，正文行距未核实，未分级。")
            continue
        ratio = info['bottom_pt']/spacing
        level = '重点处理' if ratio > 6 else '建议优化' if ratio > 3 else '正常'
        info.update(line_spacing_pt=spacing, spacing_source=source,
                    bottom_lines=round(ratio,3),status=level)
        if ratio <= 3:
            continue
        info['gaps'].append(dict(zone='页底',lines=round(ratio,3)))
        if not info['exempt']:
            report.issue(where+f"页底（距页顶 {info['bottom_start_pct']:g}% 起）",
                         '〔页底留白，需对照相邻段落〕',
                         f"约 {ratio:.2f} 行（{source} {spacing:g} pt），{level}",
                         '排除章末等有意留白后，优先补充有据的分析或精简重复语句以回排下页内容，再考虑等比调整图片、优化表格及分页。')
