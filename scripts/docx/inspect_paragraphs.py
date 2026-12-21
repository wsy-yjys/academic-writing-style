import re
from common.check_equations import numbers
from .inspect_styles import W,M,load,style
from .inspect_tables import coordinates
from .inspect_fields import check
from common.check_equations import check as equation


def read(path, report=None, english=False):
    root,styles = load(path)
    cells = coordinates(root)
    paragraphs = list(root.iter(W+'p'))
    lines,items = [],[]
    for i,p in enumerate(paragraphs,1):
        text = ''.join(n.text or '' for n in p.iter() if n.tag in (W+'t',M+'t'))
        cell,scope = cells.get(p,('','正文'))
        loc = f'{cell} 正文XML第{i}段（页行未核实）'.strip()
        lines.append((loc,text))
        if text.strip():
            role,fmt = style(p,styles)
            items.append((loc,text,scope+'/'+role,fmt))
    if report is not None:
        check(root,lines,report)
        report.notes.append('DOCX 正文 XML 顺序含空段与单元格，格序不展开合并列。样式仅采段落继承链和首个直接文本运行。未刷新域或核对页眉页脚。')
        tags = []
        for i,p in enumerate(paragraphs):
            if p.find('.//'+M+'oMathPara') is not None:
                tag = re.search(r'[（(](\d+(?:[.-]\d+)*)[）)]\s*$',lines[i][1])
                if tag and any(tag[0].strip() in (t.text or '') for t in p.iter(W+'t')):
                    tags.append((*lines[i],tag[1]))
                for r in p.iter(M+'r'):
                    st = r.find(M+'rPr/'+M+'sty')
                    if st is not None and st.get(M+'val') in ('i','bi') and r.findtext(M+'t') in ('sin','cos','log','exp','lim'):
                        report.issue(*lines[i],'函数名称显式设为斜体','核对函数名是否应使用正体。')
                equation(report,*lines[i],lines[i+1][1] if i+1<len(lines) else '',english)
        numbers(report,tags)
        report.stats['math_objects'] = sum(1 for _ in root.iter(M+'oMath'))
    return lines,items
