from collections import Counter
from .inspect_fonts import record
from .inspect_pagination import measure, finish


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
        measures = []
        report.notes.append(f'完全空白检查含页眉页脚。正文区排除顶部 {options.top_margin:g}%、底部 {options.bottom_margin:g}% 和左右各 6%。'
                            '只分级页底留白，超过 3 行建议优化，超过 6 行重点处理。请核对边距及合理留白。')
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
            if not current:
                report.notes.append(f'PDF 第{n}页未提取到文本，需目检图片、扫描件或留白。')
            measures.append(measure(page,blocks,options))
            lines.extend(current)
    finish(measures,report,options)
    report.stats['pdf_fonts'] = [{'font':k[0],'pt':k[1],'rgb':f'#{k[2]:06X}','chars':v} for k,v in fonts.items()]
    report.notes.append('PDF 页为物理页，行按提取顺序计数。未做 OCR，视觉裁切、公式字形和表格布局需目检。')
    return lines
