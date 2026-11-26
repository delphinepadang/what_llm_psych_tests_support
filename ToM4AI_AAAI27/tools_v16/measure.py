import re,subprocess,sys
pdf=sys.argv[1]
subprocess.run(['pdftotext','-f','1','-l','2','-bbox',pdf,'/tmp/m.html'])
html=open('/tmp/m.html').read()
for i,pg in enumerate(html.split('<page ')[1:],1):
    words=re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>',pg)
    for name,col in (('left',[w for w in words if float(w[0])<300]),('right',[w for w in words if float(w[0])>=300])):
        lines={}
        for w in col: lines.setdefault(round(float(w[3]),1),[]).append(w[4])
        ys=sorted(lines)
        cap=[y for y in ys if lines[y][0]=='Figure' and len(lines[y])>1 and lines[y][1]=='1:']
        info=f' | figure caption at {cap[0]}' if cap else ''
        print(f'page {i} {name}: first {ys[0]} last {ys[-1]} spare {(702-ys[-1])/12:.1f} lines | {" ".join(lines[ys[-1]])[:45]}{info}')
