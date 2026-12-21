import hashlib
import html
import json


class Report:
    def __init__(self, files):
        self.files = {}
        for p in files:
            if p:
                digest = hashlib.sha256()
                with p.open('rb') as stream:
                    for chunk in iter(lambda: stream.read(65536), b''):
                        digest.update(chunk)
                self.files[str(p)] = digest.hexdigest()
        self.notes = ['只读初筛。未核实语义、实际规范适用性及文献真实性。']
        self.rows = []
        self.stats = {}

    def issue(self, loc, excerpt, problem, suggestion):
        excerpt = ' '.join(excerpt.split()) or '原文未核实'
        self.rows.append([f'F{len(self.rows)+1:02}', loc,
                          excerpt[:120] + ('…' if len(excerpt)>120 else ''),
                          problem, suggestion])

    def render(self, as_json=False):
        headers = ['编号', '具体位置', '原文内容', '当前问题', '修改建议']
        if as_json:
            return json.dumps(dict(inputs=self.files, coverage=self.notes, statistics=self.stats,
                                   issues=[dict(zip(headers, row)) for row in self.rows]),
                              ensure_ascii=False, indent=2)
        def clean(s):
            return html.escape(str(s)).replace('|', '&#124;').replace('\n',' ').replace('\r',' ')
        def line(row):
            return '| ' + ' | '.join(map(clean, row)) + ' |'
        parts = ['# 待审核清单', '']
        parts.extend(f'- {clean(p)} · SHA-256 {h}' for p,h in self.files.items())
        parts.extend('- '+clean(s) for s in self.notes)
        parts.extend(['',line(headers),line(['---']*5)])
        parts.extend(map(line,self.rows))
        parts.append('\n请确认拟修改的编号。未修改输入文件。' if self.rows else
                     '\n检查范围内未检出候选项，仍需人工复核。')
        return '\n'.join(parts)
