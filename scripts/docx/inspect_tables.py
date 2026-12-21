from .inspect_styles import W


def coordinates(root):
    index = {}
    for t,table in enumerate(root.iter(W+'tbl'),1):
        for i,row in enumerate(table.findall(W+'tr'),1):
            for j,cell in enumerate(row.findall(W+'tc'),1):
                for paragraph in cell.findall(W+'p'):
                    loc = f'表格{t}第{i}行第{j}格'
                    header = row.find(W+'trPr/'+W+'tblHeader')
                    head = header is not None and header.get(W+'val','1') not in ('0','false','off')
                    kind = '表头' if head else '首行' if i==1 else '后续行'
                    index[paragraph] = (loc,f'表格{t}/{kind}/{len(row.findall(W+"tc"))}格布局/第{j}格')
    return index
