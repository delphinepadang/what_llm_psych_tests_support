"""Accept all tracked changes in a .docx by XML stripping (no LibreOffice re-save).
Usage: python3 accept_all.py in.docx out.docx"""
import sys, zipfile, shutil
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def q(t): return '{%s}%s'%(W,t)
def accept(root):
    # paragraphs whose mark is deleted: merge with next paragraph
    for p in list(root.iter(q('p'))):
        ppr=p.find(q('pPr'))
        if ppr is not None:
            rpr=ppr.find(q('rPr'))
            if rpr is not None and rpr.find(q('del')) is not None:
                nxt=p.getnext()
                if nxt is not None and nxt.tag==q('p'):
                    # move runs of p to start of nxt (keep nxt's pPr)
                    nppr=nxt.find(q('pPr'))
                    idx=1 if nppr is not None else 0
                    for child in [c for c in p if c.tag!=q('pPr')]:
                        nxt.insert(idx,child); idx+=1
                    p.getparent().remove(p)
    for tag in ('del','moveFrom'):
        for el in list(root.iter(q(tag))):
            par=el.getparent()
            if par is not None and par.tag==q('rPr'):
                par.remove(el)  # paragraph-mark/run-mark markers
            elif par is not None:
                par.remove(el)
    for tag in ('ins','moveTo'):
        for el in list(root.iter(q(tag))):
            par=el.getparent()
            if par is None: continue
            if par.tag==q('rPr'):
                par.remove(el); continue
            i=par.index(el)
            for c in list(el):
                par.insert(i,c); i+=1
            par.remove(el)
    for tag in ('pPrChange','rPrChange','sectPrChange','tblPrChange','trPrChange','tcPrChange','numberingChange'):
        for el in list(root.iter(q(tag))):
            el.getparent().remove(el)
    for tag in ('moveFromRangeStart','moveFromRangeEnd','moveToRangeStart','moveToRangeEnd'):
        for el in list(root.iter(q(tag))):
            el.getparent().remove(el)
    return root
src,dst=sys.argv[1],sys.argv[2]
zin=zipfile.ZipFile(src)
zout=zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED)
for item in zin.infolist():
    data=zin.read(item.filename)
    if item.filename in ('word/document.xml','word/footnotes.xml','word/endnotes.xml'):
        root=etree.fromstring(data)
        accept(root)
        data=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
    zout.writestr(item,data)
zout.close()
# sanity
z=zipfile.ZipFile(dst); x=z.read('word/document.xml').decode()
import re
print('remaining ins/del:',len(re.findall(r'<w:(ins|del|moveFrom|moveTo)\b',x)))
