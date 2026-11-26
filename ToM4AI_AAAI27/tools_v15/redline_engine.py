"""Tracked-change editing on top of an existing tracked .docx.

All new revisions are authored by AUTHOR. Text that was inserted by an earlier
revision (w:ins) and is now deleted is removed outright (as Word does for the
same author), so the document stays a single v1 -> vN redline.
"""
import copy, difflib, re
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
XML_SPACE = '{http://www.w3.org/XML/1998/namespace}space'
AUTHOR = 'Delphine Dang'
DATE = '2026-11-18T10:00:00Z'


def q(t):
    return '{%s}%s' % (W, t)


class Redliner:
    def __init__(self, root):
        self.root = root
        ids = [int(x) for x in root.xpath('//@w:id', namespaces={'w': W}) if x.isdigit()]
        self.next_id = max(ids) + 1 if ids else 1

    def _id(self):
        i = self.next_id
        self.next_id += 1
        return str(i)

    # ---------- reading ----------
    @staticmethod
    def _in(el, tag, stop):
        a = el.getparent()
        while a is not None and a is not stop:
            if a.tag == q(tag):
                return a
            a = a.getparent()
        return None

    def visible_runs(self, p):
        """Runs (in order) whose text is visible after accepting all changes."""
        out = []
        for r in p.iter(q('r')):
            if self._in(r, 'del', p) is not None or self._in(r, 'moveFrom', p) is not None:
                continue
            out.append(r)
        return out

    @staticmethod
    def run_text(r):
        return ''.join(t.text or '' for t in r.findall(q('t')))

    def ptext(self, p):
        return ''.join(self.run_text(r) for r in self.visible_runs(p))

    def paragraphs(self):
        return list(self.root.iter(q('p')))

    def find_para(self, prefix):
        hits = [p for p in self.paragraphs() if self.ptext(p).startswith(prefix)]
        if len(hits) != 1:
            raise ValueError('prefix %r matched %d paragraphs' % (prefix, len(hits)))
        return hits[0]

    # ---------- low-level edits ----------
    def _split(self, r, off):
        """Split run r at char offset off; returns the new right-hand run."""
        ts = r.findall(q('t'))
        assert len(ts) == 1, 'run with %d w:t' % len(ts)
        t = ts[0]
        txt = t.text or ''
        if off <= 0 or off >= len(txt):
            raise ValueError('bad split')
        r2 = copy.deepcopy(r)
        t.text = txt[:off]
        t.set(XML_SPACE, 'preserve')
        t2 = r2.find(q('t'))
        t2.text = txt[off:]
        t2.set(XML_SPACE, 'preserve')
        r.addnext(r2)
        return r2

    def _isolate(self, p, a, b):
        """Split runs so that visible chars [a,b) are exactly covered by whole runs."""
        for pos in (a, b):
            acc = 0
            for r in self.visible_runs(p):
                n = len(self.run_text(r))
                if acc < pos < acc + n:
                    self._split(r, pos - acc)
                    break
                acc += n
        runs, acc = [], 0
        for r in self.visible_runs(p):
            n = len(self.run_text(r))
            if n and acc >= a and acc + n <= b:
                runs.append(r)
            acc += n
        return runs

    def _top(self, r, p):
        node = r
        while node.getparent() is not p and node.getparent().tag in (q('ins'), q('hyperlink'), q('smartTag')):
            node = node.getparent()
        return node

    def _new_ins(self):
        e = etree.Element(q('ins'))
        e.set(q('id'), self._id()); e.set(q('author'), AUTHOR); e.set(q('date'), DATE)
        return e

    def _new_del(self):
        e = etree.Element(q('del'))
        e.set(q('id'), self._id()); e.set(q('author'), AUTHOR); e.set(q('date'), DATE)
        return e

    @staticmethod
    def _clean_rpr(rpr):
        if rpr is None:
            return None
        rpr = copy.deepcopy(rpr)
        for tag in ('rPrChange', 'ins', 'del'):
            for e in rpr.findall(q(tag)):
                rpr.remove(e)
        return rpr

    def _make_run(self, text, rpr):
        r = etree.Element(q('r'))
        if rpr is not None and len(rpr):
            r.append(rpr)
        t = etree.SubElement(r, q('t'))
        t.text = text
        t.set(XML_SPACE, 'preserve')
        return r

    def delete(self, p, a, b):
        runs = self._isolate(p, a, b)
        first_rpr = self._clean_rpr(runs[0].find(q('rPr'))) if runs else None
        last_anchor = None
        for r in runs:
            ins = self._in(r, 'ins', p)
            if ins is not None and ins.get(q('author')) == AUTHOR:
                # text that never existed in v1: remove outright
                prev = r.getprevious()
                anchor = ins.getprevious() if len(ins) == 1 else None
                ins.remove(r)
                if len(ins) == 0:
                    last_anchor = anchor
                    ins.getparent().remove(ins)
                continue
            d = self._new_del()
            r.addprevious(d)
            d.append(r)
            for t in r.findall(q('t')):
                t.tag = q('delText')
            last_anchor = d
        return first_rpr

    def insert(self, p, a, text, rpr=None, italic_spans=()):
        """Insert text before visible char a (a may equal len)."""
        if not text:
            return
        vis = self.visible_runs(p)
        # find run ending exactly at a (to insert after) by splitting
        acc = 0
        anchor = None
        if a > 0:
            for r in vis:
                n = len(self.run_text(r))
                if acc < a < acc + n:
                    self._split(r, a - acc)
                    anchor = r
                    break
                if acc + n == a and n:
                    anchor = r
                    # keep scanning: there may be deleted siblings after; we insert right after this run
                    break
                acc += n
        if rpr is None:
            rpr = self._clean_rpr(anchor.find(q('rPr'))) if anchor is not None else None
        ins = self._new_ins()
        # build runs, honouring italic spans given as (start,end) offsets in text
        pieces = []
        cuts = sorted(set([0, len(text)] + [x for s in italic_spans for x in s]))
        for s, e in zip(cuts, cuts[1:]):
            it = any(s >= a0 and e <= b0 for a0, b0 in italic_spans)
            pieces.append((text[s:e], it))
        for seg, it in pieces:
            rp = copy.deepcopy(rpr) if rpr is not None else etree.Element(q('rPr'))
            for e in rp.findall(q('i')):
                rp.remove(e)
            if it:
                rp.insert(0, etree.Element(q('i')))
            ins.append(self._make_run(seg, rp))
        if anchor is None:
            ppr = p.find(q('pPr'))
            if ppr is not None:
                ppr.addnext(ins)
            else:
                p.insert(0, ins)
        else:
            # if the anchor sits inside an earlier w:ins followed by more runs,
            # split that w:ins so the new insertion lands right after the anchor
            par = anchor.getparent()
            if par.tag == q('ins') and par.getparent() is p:
                following = list(anchor.itersiblings())
                if following:
                    tail = etree.Element(q('ins'))
                    for k, v in par.attrib.items():
                        tail.set(k, v)
                    tail.set(q('id'), self._id())
                    for f in following:
                        tail.append(f)
                    par.addnext(tail)
            top = self._top(anchor, p)
            # skip over any w:del that immediately follows (put insertion after deletions)
            nxt = top.getnext()
            while nxt is not None and nxt.tag == q('del'):
                top = nxt
                nxt = top.getnext()
            top.addnext(ins)

    # ---------- high-level ----------
    TOKEN = re.compile(r'\s+|[^\s\w]|\w+', re.UNICODE)

    def rewrite(self, p, new, merge_gap=2):
        old = self.ptext(p)
        if old == new:
            return 0
        ot = self.TOKEN.findall(old)
        nt = self.TOKEN.findall(new)
        assert ''.join(ot) == old and ''.join(nt) == new
        sm = difflib.SequenceMatcher(None, ot, nt, autojunk=False)
        ops = [list(o) for o in sm.get_opcodes()]
        # merge tiny equal gaps between changes for readable redlines
        merged = []
        for op in ops:
            if merged and op[0] != 'equal' and merged[-1][0] != 'equal':
                m = merged[-1]
                m[0] = 'replace'; m[2] = op[2]; m[4] = op[4]
                continue
            if (merged and op[0] == 'equal' and (op[2] - op[1]) <= merge_gap
                    and merged[-1][0] != 'equal' and op is not ops[-1]):
                m = merged[-1]
                m[0] = 'replace'; m[2] = op[2]; m[4] = op[4]
                continue
            merged.append(op)
        # char offsets
        ocum = [0]
        for tkn in ot:
            ocum.append(ocum[-1] + len(tkn))
        ncum = [0]
        for tkn in nt:
            ncum.append(ncum[-1] + len(tkn))
        n = 0
        for tag, i1, i2, j1, j2 in reversed(merged):
            if tag == 'equal':
                continue
            a, b = ocum[i1], ocum[i2]
            ins_text = new[ncum[j1]:ncum[j2]]
            rpr = None
            if b > a:
                rpr = self.delete(p, a, b)
            self.insert(p, a, ins_text, rpr=rpr)
            n += 1
        got = self.ptext(p)
        assert got == new, 'rewrite mismatch:\n%r\n%r' % (got, new)
        return n

    def insert_paragraph_after(self, ref_p, segments, ppr_src=None):
        """New tracked paragraph after ref_p, copying pPr from ppr_src (default ref_p). segments: [(text, italic)]."""
        newp = etree.Element(q('p'))
        ppr = (ppr_src if ppr_src is not None else ref_p).find(q('pPr'))
        ppr = copy.deepcopy(ppr) if ppr is not None else etree.Element(q('pPr'))
        for e in ppr.findall(q('pPrChange')):
            ppr.remove(e)
        rpr = ppr.find(q('rPr'))
        if rpr is None:
            rpr = etree.SubElement(ppr, q('rPr'))
        for e in list(rpr):
            if e.tag in (q('ins'), q('del')):
                rpr.remove(e)
        mark = etree.SubElement(rpr, q('ins'))
        mark.set(q('id'), self._id()); mark.set(q('author'), AUTHOR); mark.set(q('date'), DATE)
        newp.append(ppr)
        for text, it in segments:
            ins = self._new_ins()
            rp = etree.Element(q('rPr'))
            if it:
                etree.SubElement(rp, q('i'))
            ins.append(self._make_run(text, rp))
            newp.append(ins)
        ref_p.addnext(newp)
        return newp


def delete_paragraph(R, p):
    """Tracked deletion of a whole paragraph (text and paragraph mark)."""
    txt = R.ptext(p)
    if txt:
        R.delete(p, 0, len(txt))
    ppr = p.find(q('pPr'))
    if ppr is None:
        ppr = etree.SubElement(p, q('pPr')); p.insert(0, ppr)
    rpr = ppr.find(q('rPr'))
    if rpr is None:
        rpr = etree.SubElement(ppr, q('rPr'))
    ins_mark = rpr.find(q('ins'))
    if ins_mark is not None and ins_mark.get(q('author')) == AUTHOR:
        # paragraph itself was added in an earlier revision: drop it entirely
        # (any v1 text inside would have been wrapped in w:del; keep only if present)
        if not list(p.iter(q('delText'))):
            p.getparent().remove(p)
            return
    d = etree.SubElement(rpr, q('del'))
    d.set(q('id'), R._id()); d.set(q('author'), AUTHOR); d.set(q('date'), DATE)
