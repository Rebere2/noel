# étape 2 : gcc -O3 enc.c -o enc -lm && python3 pack.py
# images -> fichiers lus par noel.sh : une suite de "différences" ANSI, compressées
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import subprocess,struct,gzip,numpy as np,cv2,re,sys,os
FPS,N,LOOP,X=20,380,300,20
src=open('scene.html').read().split('<script id="code">')[1].split('\n')
a=next(i for i,l in enumerate(src) if 'le sapin, aiguille' in l); b=next(i for i,l in enumerate(src) if 'la boîte, son couvercle' in l)
code=src[a:b-1]; KW=re.compile(r'\b(function|const|let|for|of|if|return|new|while)\b')
def line(i,C,k): # une ligne de code, k = luminosité 0..1
    left=max(1,(C-112)//2); w=C-left-2; g=int(236+k*12)
    if not 0<=i<len(code): return ' '*(C)
    no=f'{a+i+1:>3}  '; t=code[i][:w-5]; pad=' '*(w-5-len(t))
    if t.strip().startswith('//'): body=f'\x1b[38;5;{int(234+k*8)}m{t}'
    elif k>.45: body=f'\x1b[38;5;{g}m'+KW.sub(lambda m:f'\x1b[38;5;{161 if k>.8 else 125}m{m[1]}\x1b[38;5;{g}m',t)
    else: body=f'\x1b[38;5;{g}m{t}'
    return ' '*left+f'\x1b[38;5;{int(234+k*5)}m{no}'+body+pad
imgs=[cv2.imread(f'cap/{i:04d}.jpg') for i in range(N)]
for i in range(X):
    k=i/X; imgs[N-X+i]=cv2.addWeighted(imgs[N-X+i],1-k,imgs[LOOP-X+i],k,0)
def variant(name,C,S,R,tc,lr,lt,da):
    raw=bytearray()
    for im in imgs:
        s=cv2.resize(im,(2*C,2*S),interpolation=cv2.INTER_AREA).astype(np.float32)
        s=s+(s-cv2.GaussianBlur(s,(0,0),.9))*.55
        g=s.mean(2,keepdims=True); s=g+(s-g)*(1.22 if tc else 1.45); s=np.clip(s,0,255)/255
        s=s**.90 if tc else np.clip((s-.035)*1.06,0,1)**.86
        s=255*s*np.minimum(1,(2*S-np.arange(2*S)-.5)/(2*S*.13))[:,None,None]**.8
        raw+=np.clip(s,0,255).astype(np.uint8)[:,:,::-1].tobytes()
    q=subprocess.run(['./enc',str(C),str(S),str(tc),'0',str(LOOP),str(lr),str(lt),str(da)],input=bytes(raw),capture_output=True,check=True); o=q.stdout
    fr=[];p=0
    while p<len(o): L=struct.unpack_from('<i',o,p)[0]; fr.append(o[p+4:p+4+L]); p+=4+L
    P=R-S; rows=P-3; prev=None; left=max(1,(C-112)//2)
    for i in range(N): # le code défile, puis laisse la place à la phrase
        t=i/FPS; y=round((len(code)-1)*(1-(1-min(1,t/12.2))**1.35))
        if y!=prev:
            prev=y; s=b''
            for r in range(rows):
                j=y-rows+1+r+min(rows//2,len(code)-1-y); k=1-abs((r+.5)/rows-.55)*1.7
                s+=bytes([1,S+2+r,1])+b'\x1b[48;5;16m'+line(j,C,max(0,min(1,k))).encode()
            fr[i]+=s
    head=f'NOEL1 {C} {R} {len(fr)} {LOOP} {FPS} {int(12.5*FPS)} {R-1} {left+1}\n'.encode()
    d=head+b''.join(struct.pack('<I',len(f))+f for f in fr)
    os.makedirs('../images',exist_ok=True); fn=f'../images/{name}.gz'
    with open(fn,'wb') as h: h.write(gzip.compress(d,9,mtime=0))
    print(name,q.stderr.decode(),'brut',round(len(d)/1e6,1),'Mo, compressé',round(os.path.getsize(fn)/1e6,2),'Mo, max/image',max(map(len,fr[1:]))//1024,'Ko')
if __name__=='__main__':
    for arg in sys.argv[1:] or ['grand-256,240,60,70,0,230,120,0','moyen-256,150,37,45,0,200,200,0','petit-256,80,20,24,0,120,120,0',
                               'grand-rvb,240,60,70,1,200,160,0','moyen-rvb,150,37,45,1,160,140,0','petit-rvb,80,20,24,1,90,80,0']:
        n,C,S,R,tc,lr,lt,da=arg.split(','); variant(n,int(C),int(S),int(R),int(tc),float(lr),float(lt),float(da))
