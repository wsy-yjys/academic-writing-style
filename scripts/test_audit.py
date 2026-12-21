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
        def body(p,step,bottom,offset=95):
            for y in range(offset,500,step):
                p.insert_text((65,y),'Normal body paragraph for testing.')
            p.draw_rect((60,510,540,bottom),color=None,fill=(0,0,0))
            p.insert_text((290,768),'1')
        page()
        page().insert_text((290,768),'2')
        page().insert_text((70,40),'Header')
        body(page(),20,660)  # 3 lines
        body(page(),20,640)  # 4 lines
        body(page(),20,600)  # 6 lines
        body(page(),20,580)  # 7 lines
        body(page(),16,660)  # same gap as page 4, smaller leading
        body(page(),20,720,300)  # large top gap only
        p = page()
        p.insert_text((80,100),'Above a large gap')
        p.draw_rect((60,550,540,720),color=None,fill=(0,0,0))
        p = page()
        img = pymupdf.Pixmap(pymupdf.csRGB,pymupdf.IRect(0,0,50,64),False)
        img.clear_with(100)
        p.insert_image((50,80,550,720),stream=img.tobytes('png'))
        p = page()
        for y in range(80,721,40):
            p.draw_line((60,y),(540,y))
        p.draw_rect((60,80,540,720))
        page().insert_text((80,130),'End of chapter')
        doc.new_page(width=480,height=620).insert_text((50,150),'Short text')
        doc.save(path)
    initial = path.read_bytes()
    result = d/'gap.json'
    run(path,'--allow-whitespace',13,'-o',result)
    data = json.loads(result.read_bytes())
    rows = data['statistics']['whitespace']
    assert [x['kind'] for x in rows[:3]] == ['完全空白页','正文空白页','正文空白页']
    assert [x['status'] for x in rows[3:8]] == ['正常'] + ['重点处理']*4,rows
    assert rows[7]['line_spacing_pt']==16 and 3 < rows[7]['bottom_lines'] < 4
    assert all(x['status']=='正常' for x in rows[8:12])
    assert rows[12]['exempt'] and rows[12]['spacing_source']=='同尺寸页面基线'
    assert rows[13]['status']=='行距未核实' and len(data['issues'])==7
    assert '第13页页底' in run(path)
    assert '第14页页底（' in run(path,'--line-spacing-pt',18)
    assert '第5页页底' not in run(path,'--bottom-margin',15)
    run(path,'--allow-whitespace',15,fails=True)
    run(path,'--line-spacing-pt',0,fails=True)
    run(path,'--top-margin',90,fails=True)
    assert initial==path.read_bytes()
    print('PASS full/body blank, footer, leading, 3/4/6/7 lines, top/interior ignored, table, image, exemption, read-only')


if __name__=='__main__':
    with TemporaryDirectory() as folder:
        test(Path(folder))
        test_whitespace(Path(folder))
