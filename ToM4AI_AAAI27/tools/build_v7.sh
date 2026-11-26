set -e
SK=/root/.claude/skills/synced/91876c71-9dfc-444c-97bc-3e080d481e9d_9744fa14-95a3-4baa-ad70-42a4d474a763/docx
cd /home/claude/work && rm -rf u3 u3c r7 && python3 -I -c "import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall('u3')" v1.docx && python3 $SK/scripts/merge_runs.py u3/ >/dev/null
python3 -I /home/claude/scripts/redline_v7.py u3 /home/claude/check/out_fig/Fig1_rmet_tom4ai.png /home/claude/check/out_an/FigA1_items.png
T=out7/v7_ToM4AI_extended_abstract_tracked.docx; rm -f $T; (cd u3 && zip -XrDyq ../$T .); zip -d $T '*/' >/dev/null 2>&1 || true
python3 $SK/scripts/office/validate.py $T --original v1.docx --author "Delphine Dang"
cp -r u3 u3c && python3 -I - << 'PY'
import re
p='u3c/word/document.xml'; x=open(p,encoding='utf8').read()
x=re.sub(r'<w:del w:id="\d+"[^>]*>.*?</w:del>','',x,flags=re.S)
x=re.sub(r'<w:ins w:id="\d+"[^>]*/>','',x)
x=re.sub(r'<w:ins w:id="\d+"[^>]*>(.*?)</w:ins>',r'\1',x,flags=re.S)
x=re.sub(r'<w:pPrChange w:id="\d+"[^>]*>.*?</w:pPrChange>','',x,flags=re.S)
x=x.replace('<w:rPr></w:rPr>','').replace('<w:trPr></w:trPr>','')
assert 'w:del ' not in x and 'w:ins ' not in x and 'delText' not in x
open(p,'w',encoding='utf8').write(x)
PY
C=out7/v7_ToM4AI_extended_abstract_clean.docx; rm -f $C; (cd u3c && zip -XrDyq ../$C .); zip -d $C '*/' >/dev/null 2>&1 || true
python3 $SK/scripts/office/validate.py $C
mkdir -p r7 && cp $C r7/clean.docx && cd r7 && timeout 120 soffice --headless --convert-to pdf clean.docx >/dev/null 2>&1; pdfinfo clean.pdf | grep Pages; pdftoppm -r 80 -png clean.pdf p
