from collections import Counter, defaultdict


def compare(items, report, template=None):
    def groups(data):
        values = defaultdict(Counter)
        for loc,text,role,fmt in data:
            for k,v in fmt.items():
                values[role,k][v] += 1
        return values
    base = groups(template if template is not None else items)
    report.stats['style_samples'] = {str(key):dict(v) for key,v in groups(items).items()}
    report.notes.append('同角色可解析属性对照。主题、复杂继承、局部强调及实际渲染需复核。')
    if template is not None:
        if not (set(base) & set(groups(items))):
            report.notes.append('未找到可对照的模板样式属性，需人工核对。')
        report.notes.append('仅按模板中同名段落样式的可比样本比对，未匹配角色不作推断。')
    for loc,text,role,fmt in items:
        diff = []
        for key,v in fmt.items():
            values = base.get((role,key))
            if not values:
                continue
            ref,count = values.most_common(1)[0]
            if count*2 > sum(values.values()) and v != ref:
                diff.append(f'{key} {v}（参照 {ref}）')
        if diff:
            report.issue(loc,text,role+' 属性差异，'+'、'.join(diff),
                         '核实是否为有意差异，再决定是否沿用参照样式。')
