# Compara las salidas de dos recorridos del piloto: Excel celda a celda, imagenes pixel a pixel, PDF byte a byte
import sys, os, hashlib, openpyxl
from PIL import Image, ImageChops
def archivos(b):
    r={}
    for d,_,fs in os.walk(b):
        for f in fs:
            n=os.path.relpath(os.path.join(d,f),b).replace('\\','/')
            if n.split('/')[0] in ('flujos_pdf','flujos_excel','corto_pdf','corto_excel','coord'): r[n]=os.path.join(d,f)
    return r
A,B=map(archivos,sys.argv[1:3]); dif=sorted(set(A)^set(B)); n={'xlsx':0,'png':0,'pdf':0}; celdas=0
for k in sorted(set(A)&set(B)):
    e=k.rsplit('.',1)[1]; n[e]+=1
    if e=='xlsx':
        x,y=[openpyxl.load_workbook(z[k]) for z in (A,B)]
        for h in x.sheetnames:
            v=[[c.value for c in f] for f in x[h].iter_rows()]; w=[[c.value for c in f] for f in y[h].iter_rows()] if h in y.sheetnames else None
            celdas+=sum(map(len,v))
            if v!=w: dif.append(k+' hoja '+h)
        if x.sheetnames!=y.sheetnames: dif.append(k+' hojas')
    elif e=='png':
        p,q=[Image.open(z[k]).convert('RGB') for z in (A,B)]
        if p.size!=q.size or ImageChops.difference(p,q).getbbox(): dif.append(k)
    elif open(A[k],'rb').read()!=open(B[k],'rb').read(): dif.append(k)
print(n,'celdas:',celdas,'| distintos:',len(dif),dif[:6])
