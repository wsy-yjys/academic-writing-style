from collections import Counter
from .inspect_fonts import record
from .inspect_pagination import check


def read(path,report,options):
    import pymupdf
    lines = []
    fonts = Counter()
    with pymupdf.open(str(path)) as doc:
        if not doc.is_pdf or doc.needs_pass:
            raise ValueError('需要可读取的未加密 PDF')
        report.stats['pages'] = len(doc)
        if any(n < 1 or n > len(doc) for n in options.allow_whitespace):
            raise ValueError('豁免页必须是有效的 PDF 物理页码')
        report.notes.append(f'留白初筛排除页顶 {options.top_margin:g}%、页底 {options.bottom_margin:g}% 和左右各 6%。'
                            f'页底阈值 {options.bottom_gap:g}%，页首与页中阈值 {options.inner_gap:g}%，按检查区高度计算。'
                            '候选不代表违规，需核对相邻页和设计留白。')
        if options.allow_whitespace:
            report.notes.append('已指定留白豁免页 '+str(options.allow_whitespace)+'，不影响其他检查。')
        for n,page in enumerate(doc,1):
            current = []
            blocks = page.get_text('dict',flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES,sort=True)['blocks']
            for block in blocks:
                for line in block.get('lines',[]):
                    record(line['spans'],fonts)
                    text = ''.join(s['text'] for s in line['spans']).strip()
                    if not text:
                        continue
                    loc = f'PDF 第{n}页提取第{len(current)+1}行'
                    current.append((loc,text))
                    if '\ufffd' in text or '\x00' in text:
                        report.issue(loc,text,'疑似缺字或文本映射异常','对照页面字形与字体嵌入情况。')
                    if text in ('。','，','、','；',')','）'):
                        report.issue(loc,text,'疑似标点孤行','检查同行内容和单元格实际断行。')
            check(page,current,report,options)
            lines.extend(current)
    report.stats['pdf_fonts'] = [{'font':k[0],'pt':k[1],'rgb':f'#{k[2]:06X}','chars':v} for k,v in fonts.items()]
    report.notes.append('PDF 页为物理页，行按提取顺序计数。未做 OCR，视觉裁切、公式字形和表格布局需目检。')
    return lines
