from zipfile import ZipFile
import xml.etree.ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'


def load(path):
    with ZipFile(path) as z:
        tree = ET.fromstring(z.read('word/document.xml'))
        styles = ET.fromstring(z.read('word/styles.xml')) if 'word/styles.xml' in z.namelist() else []
    if tree.tag != W+'document':
        raise ValueError('仅支持常用 Transitional DOCX 命名空间')
    return tree,{x.get(W+'styleId'):x for x in styles if x.tag == W+'style'}


def props(node, kind):
    out = {}
    if node is not None:
        for tag,attr,key in (
            [('sz','val','字号(半磅)'),('rFonts','eastAsia','中文字体'),
             ('rFonts','ascii','西文字体'),('color','val','颜色'),('b','val','加粗')] if kind=='r' else
            [('jc','val','对齐'),('spacing','line','行距原值'),('spacing','lineRule','行距模式'),
             ('spacing','before','段前'),('spacing','after','段后'),('ind','firstLine','首行缩进')]):
            e = node.find(W+tag)
            if e is not None:
                v = e.get(W+attr, '1' if tag=='b' else None)
                if v is not None:
                    if tag=='b':
                        v = '0' if v in ('0','false','off') else '1'
                    out[key] = v
    return out


def style(p,styles):
    default = next((k for k,s in styles.items() if s.get(W+'default')=='1'
                    and s.get(W+'type')=='paragraph'),'')
    name = p.find(W+'pPr/'+W+'pStyle')
    key = name.get(W+'val') if name is not None else default
    role = key or '默认'
    chain = []
    while key in styles and key not in chain:
        chain.append(key)
        base = styles[key].find(W+'basedOn')
        key = base.get(W+'val') if base is not None else None
    fmt = {}
    for key in reversed(chain):
        s = styles[key]
        for k in ('r','p'):
            fmt.update(props(s.find(W+k+'Pr'),k))
        n = s.find(W+'name')
        if n is not None:
            role = n.get(W+'val',role)
    fmt.update(props(p.find(W+'pPr'),'p'))
    first = next((r for r in p.findall(W+'r') if r.findtext(W+'t','').strip()),None)
    if first is not None:
        fmt.update(props(first.find(W+'rPr'),'r'))
    return role,fmt
