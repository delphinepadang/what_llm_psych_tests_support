"""Reject all tracked changes (returns the original text) by XML stripping. Usage: reject_all.py in.docx -> prints plain text of document.xml paragraphs."""
import sys, zipfile, copy
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def q(t): return '{%s}%s'%(W,t)
root=etree.fromstring(zipfile.ZipFile(sys.argv[1]).read('word/document.xml'))
# paragraphs whose mark was inserted: merge into next
for p in list(root.iter(q('p'))):
    ppr=p.find(q('pPr'))
    if ppr is not None and ppr.find(q('rPr')) is not None and ppr.find(q('rPr')).find(q('ins')) is not None:
        nxt=p.getnext()
        content=[c for c in p if c.tag!=q('pPr')]
        if nxt is not None and nxt.tag==q('p'):
            nppr=nxt.find(q('pPr')); idx=1 if nppr is not None else 0
            for c in content: nxt.insert(idx,c); idx+=1
        p.getparent().remove(p)
for tag in ('ins','moveTo'):
    for el in list(root.iter(q(tag))):
        if el.getparent() is not None: el.getparent().remove(el)
for tag in ('del','moveFrom'):
    for el in list(root.iter(q(tag))):
        par=el.getparent()
        if par is None: continue
        if par.tag==q('rPr'): par.remove(el); continue
        i=par.index(el)
        for c in list(el): par.insert(i,c); i+=1
        par.remove(el)
for dt in root.iter(q('delText')): dt.tag=q('t')
out=[]
for p in root.iter(q('p')):
    out.append(''.join(t.text or '' for t in p.iter(q('t'))))
print('\n'.join(out))
