"""Offline regression tests with synthetic, disposable inputs."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def run(*args, fails=False):
    cmd = [sys.executable,'-B','-X','utf8',str(Path(__file__).with_name('audit.py'))]
    r = subprocess.run(cmd+list(map(str,args)),capture_output=True,encoding='utf8')
    assert r.returncode == (2 if fails else 0), (r.returncode,r.stderr,r.stdout)
    return r.stdout


def doc(path, size):
    xml = f"""<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><w:body>
    <w:p><w:r><w:rPr><w:sz w:val="{size}"/></w:rPr><w:t>Sample [2]</w:t></w:r></w:p>
    <w:tbl><w:tr><w:tc><w:p><w:r><w:instrText> REF Missing </w:instrText><w:t>A|B</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
    <w:p><m:oMathPara><m:oMath><m:r><m:t>x=1，</m:t></m:r></m:oMath></m:oMathPara></w:p>
    <w:p><w:r><w:t>参考文献</w:t></w:r></w:p><w:p><w:r><w:t>[1] Test</w:t></w:r></w:p>
    </w:body></w:document>"""
    with ZipFile(path,'w') as z:
        z.writestr('word/document.xml',xml.encode())


def test(d):
    src,base,tex,log,pdf = [d/name for name in ('原稿.docx','模板.docx','a.tex','a.log','a.pdf')]
    doc(src,26)
    doc(base,22)
    tex.write_text(r"""\label{a}\label{a}\ref{absent}
% \ref{ignored}
\begin{equation}x=1,\tag{1}\end{equation}
\begin{equation}\mathit{sin}x\tag{3}\end{equation}
""",encoding='utf8')
    log.write_text(r'Overfull \hbox',encoding='utf8')
    import pymupdf
    with pymupdf.open() as p:
        p.new_page().insert_text((30,50),'Sample [2]')
        p.new_page()
        p.save(str(pdf))
    snapshot = {x:x.read_bytes() for x in d.iterdir()}
    md = run(src,'--template',base,'--english-math')
    assert all(k in md for k in ['字号','书签','全角标点','表格1第1行第1格','文献 [2]','A&#124;B']), md
    assert '全角标点' not in run(src)
    assert '| 编号 | 具体位置 | 原文内容 | 当前问题 | 修改建议 |' in md
    assert '属性差异' not in run(src,'--template',src)
    result = run(tex,'--log',log,'--english-math')
    assert all(k in result for k in ['重复标签','absent','编译信息','不连续','斜体','式末标点']),result
    assert '目标 ignored' not in result
    assert '第2页未提取' in run(pdf)
    for app in ['word','wps']:
        text = run(src,'--template',base,'--platform',app,'--pdf',pdf)
        assert '可能对应PDF 第1页' in text,text
    out = d/'issues.json'
    run(src,'-o',out)
    saved = out.read_bytes()
    assert len(json.loads(saved)['issues'])>=2
    run(src,'-o',out,fails=True)
    assert saved==out.read_bytes()
    run(src,'-o',src,fails=True)
    run(src,'--fix',fails=True)
    assert all(x.read_bytes()==v for x,v in snapshot.items())
    print('PASS DOCX, template, Word/WPS PDF matching, TeX, logs, math, reports, no overwrite, input integrity')


def test_whitespace(d):
    import pymupdf
    path = d/'留白测试.pdf'
    with pymupdf.open() as doc:
        def page():
            return doc.new_page(width=600,height=800)
        def block(p,y1,y2):
            p.draw_rect((60,y1,540,y2),color=None,fill=(.4,.4,.4))
        p = page()
        for y in range(98,720,20):
            p.insert_text((65,y),'Normal body paragraph for layout testing.')
        p = page()
        block(p,80,560)  # exactly 25% of the checked height
        p.insert_text((290,768),'2')
        p = page()
        block(p,80,320)
        block(p,480,720)
        p = page()
        block(p,240,720)
        page()
        p = page()
        img = pymupdf.Pixmap(pymupdf.csRGB,pymupdf.IRect(0,0,50,64),False)
        img.clear_with(100)
        p.insert_image((50,80,550,720),stream=img.tobytes('png'))
        p = page()
        for y in range(80,721,40):
            p.draw_line((60,y),(540,y))
        p.draw_rect((60,80,540,720))
        p = page()
        p.insert_text((80,130),'End of chapter')
        doc.save(path)
    initial = path.read_bytes()
    result = d/'gap.json'
    run(path,'--allow-whitespace',8,'-o',result)
    data = json.loads(result.read_bytes())
    gaps = data['statistics']['whitespace']
    assert [[x['zone'] for x in p['gaps']] for p in gaps] == [
        [],['页底'],['页中'],['页首'],['整页检查区'],[],[],['页底']],gaps
    assert gaps[7]['exempt'] and len(data['issues'])==4
    assert '第8页页底' in run(path)
    assert '第2页页底' not in run(path,'--bottom-gap',26)
    assert '第3页页中' not in run(path,'--inner-gap',26)
    assert '第2页页底' not in run(path,'--bottom-margin',20)
    run(path,'--allow-whitespace',9,fails=True)
    run(path,'--inner-gap',0,fails=True)
    run(path,'--top-margin',90,fails=True)
    assert initial==path.read_bytes()
    print('PASS visual gaps, boundary, footer, table, image, exemption, options, read-only')


if __name__=='__main__':
    with TemporaryDirectory() as folder:
        test(Path(folder))
        test_whitespace(Path(folder))
