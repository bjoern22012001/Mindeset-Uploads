"""Shorts (1080x1920) aus der fertigen Folge. Angaben je Folge in kurz.py (SH).
python3 shorts.py info|still NAME t t ..|enc NAME ausgabe.mp4   (vorher audio.py laufen lassen -> stems.npz)"""
import sys, re, difflib, wave
import eng, edit as E
from eng import *
from txt import T
CWx,CHx=1080,1920; Y0,Y1=330,1590; PH=Y1-Y0; CAPY=1370
def canvas(on): eng.W,eng.H=(CWx,CHx) if on else (1920,1080)
def nrm(w): return re.sub(r"[^a-z0-9äöüß]","",w.lower())
def words(ch):
    """Wortlaut aus txt.py, Zeiten aus words.json"""
    a=T[ch].split(); w=E.WD[ch]; sm=difflib.SequenceMatcher(None,[nrm(x) for x in a],[nrm(x[2]) for x in w],autojunk=False); o=[]
    for op,i0,i1,j0,j1 in sm.get_opcodes():
        if op=="equal": o+=[(w[j0+k][0],w[j0+k][1],a[i0+k]) for k in range(i1-i0)]
        elif i1>i0:
            s=w[j0][0] if j1>j0 else (o[-1][1] if o else 0.); e=w[j1-1][1] if j1>j0 else s+.2; n=i1-i0; o+=[(s+(e-s)*k/n,s+(e-s)*(k+1)/n,a[i0+k]) for k in range(n)]
    return o
@memo
def capt(ws,n,size=76):
    f=F(size); sw=f.getlength(" "); L=[f.getlength(w) for w in ws]; W_=sum(L)+sw*(len(L)-1)
    if W_>1000: return capt(ws,n,size=int(size*1000/W_))
    im=Image.new("RGBA",(int(W_)+40,int(size*1.9)),(0,0,0,0)); d=ImageDraw.Draw(im); x=20
    for pas in (0,1):
        x=20
        for i,w in enumerate(ws): d.text((x,size*1.3),w,font=f,fill=(*(OR if i==n else WH),255),anchor="ls",**(dict(stroke_width=10,stroke_fill=(10,13,18,255)) if not pas else {})); x+=L[i]+sw
    return toSp(im)
class Short:
    def __init__(s,q):
        s.q=q; s.sp=[]; t=0.
        for c,a,b in q["spans"]: A,B=E.G(c,a),E.G(c,b); s.sp.append((t,A,B,c)); t+=B-A
        s.talk=t; s.D=t+q.get("ende",1.6); s.N=int(s.D*FPS); s.cap=[]
        W=[]
        for (t0,A,B,c),(c_,a,b) in zip(s.sp,q["spans"]):
            for x,y,w in words(c):
                if a-.02<=x<b-.02: W.append((t0+E.G(c,x)-A,t0+E.G(c,y)-A,w))
        k=[]
        for i,(x,y,w) in enumerate(W):
            k.append((x,y,w)); n=W[i+1] if i+1<len(W) else None
            if n is None or w[-1] in ".?!,:" or len(k)>=4 or len(" ".join(z[2] for z in k)+n[2])>21 or n[0]-y>.45: s.cap.append((k[0][0],min(y+.5,n[0]) if n else y+.4,k)); k=[]
    def glob(s,t):
        for t0,A,B,c in s.sp:
            if t<t0+B-A: return A+t-t0,c
        return s.sp[-1][2]-1/FPS,s.sp[-1][3]
    def crop(s,g):
        for c,a,b,cx,cw in s.q.get("crop",[]):
            if E.G(c,a)<=g<E.G(c,b): return cx,cw
        return None
    def frame(s,i):
        t=i/FPS; g,ch=s.glob(t); k=0
        while E.CL[k+1][0]<=g: k+=1
        t0,f=E.CL[k]; D=E.CL[k+1][0]-t0; canvas(0); fr,M,wh=f(g-t0,D); fr=np.ascontiguousarray(fr); flat=wh==(1,1)
        cx,cw=s.crop(g) or (.5,1400 if flat else 1080*CWx/PH); x0=max(0,min(1920-cw,cx*1920-cw/2)); k1=CWx/cw; h=1080*k1; y0=(Y0+Y1)/2-h/2
        A=np.array([[k1,0,-x0*k1],[0,k1,y0]],np.float32); pic=cv2.warpAffine(fr,A,(CWx,CHx),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        bgd=cv2.resize(cv2.GaussianBlur(cv2.resize(fr[:,int(x0):int(x0+cw)],(108,192),interpolation=cv2.INTER_AREA),(0,0),9),(CWx,CHx),interpolation=cv2.INTER_CUBIC); bgd=cv2.convertScaleAbs(bgd,alpha=.55)
        q=("msk",round(y0),round(h))
        if q not in eng._sp: yy=np.arange(CHx,dtype=np.float32); m=np.clip(np.minimum(yy-y0,y0+h-yy)/90,0,1); m=m*m*(3-2*m); eng._sp[q]=np.repeat(m[:,None],CWx,1)
        m=eng._sp[q]; out=cv2.blendLinear(pic,bgd,m,1-m); canvas(1); mp=lambda ax,ay:(lambda p:((p[0]-x0)*k1,p[1]*k1+y0))(anchor(M,wh,ax,ay))
        if not flat and t<s.talk:
            for a,b,kind,o in E.OV:
                if kind!="lab" or not a<=g<b or not o["a"]: continue
                if any(E.G(c,x)<=g<E.G(c,y) for c,x,y in s.q.get("ohne",[])): continue
                e=ease((g-a)/.3)*ease((b-g)/.2); sp=pill(o["txt"],o["size"],o["col"],icon=o["icon"]); x,y=mp(*o["a"]); w2,h2=sp.shape[1]/2+30,sp.shape[0]/2; X=max(w2,min(CWx-w2,x+o["d"][0]*.6)); Y=max(Y0+h2+40,min(CAPY-190,y+o["d"][1]*.8)); line(out,(x,y),(X,Y),WH,4,e); blend(out,sp,X,Y,e)
        for c,a,b,fn in s.q.get("extra",[]):
            A_,B_=E.G(c,a),E.G(c,b)
            if A_<=g<B_ and t<s.talk: fn(out,g-A_,B_-A_,mp)
        # Titel, Untertitel, Schluss
        blend(out,text(s.q["titel"],s.q.get("tgr",78),WH,"Bold",10),540,225,1.)
        for a,b,ws in s.cap:
            if not a<=t<b: continue
            n=max([0]+[j for j,w in enumerate(ws) if t>=w[0]-.04]); blend(out,capt(tuple(w[2] for w in ws),n),540,CAPY,1.)
        e=ease((t-s.talk+.15)/.35)
        if e>0: out=dark(out,.35*e).copy(); blend(out,text("DECKEL AUF",120,OR,"Bold",10),540,860,e); blend(out,text(s.q["schluss"],60,WH,"Bold",8),540,1010,e)
        canvas(0); return out
    def audio(s,o):
        SR=48000; z=np.load("stems.npz"); vf=z["vf"].astype(np.float32); mu=z["mu"].astype(np.float32); n=int(s.D*SR); y=np.zeros(n,np.float32)
        for t0,A,B,c in s.sp:
            v=vf[int(A*SR):int(B*SR)].copy(); f=int(.02*SR); v[:f]*=np.linspace(0,1,f); v[-f:]*=np.linspace(1,0,f); a=int(t0*SR); v=v[:n-a]; y[a:a+len(v)]+=v
        m=mu[6*SR:6*SR+n].copy(); x=np.arange(n)/SR; m*=np.interp(x,[0,.3,s.talk,s.talk+.4,s.D-.5,s.D],[.5,.65,.65,1.2,1.,0]); y=np.tanh(y+m); st=(np.stack([y,y],1)*31000).astype(np.int16)
        w=wave.open(o,"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
if __name__=="__main__":
    from kurz import SH
    if sys.argv[1]=="info":
        for k,q in SH.items(): s=Short(q); print(k,round(s.D,1),"s |"," / ".join(" ".join(w[2] for w in c[2]) for c in s.cap))
    elif sys.argv[1]=="still":
        s=Short(SH[sys.argv[2]]); os.makedirs("chk",exist_ok=True)
        ts=[float(x) for x in sys.argv[3:]] or [s.D*(i+.5)/18 for i in range(18)]; im=[cv2.resize(s.frame(int(t*FPS)),(360,640),interpolation=cv2.INTER_AREA) for t in ts]; im+=[np.zeros_like(im[0])]*(-len(im)%6); cv2.imwrite(f"chk/short_{sys.argv[2]}.jpg",np.vstack([np.hstack(im[i:i+6]) for i in range(0,len(im),6)]),[1,88])
    else:
        s=Short(SH[sys.argv[2]]); o=sys.argv[3]; s.audio(o+".wav")
        p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{CWx}x{CHx}","-r",str(FPS),"-i","-","-i",o+".wav","-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-c:v","libx264","-crf","19","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart","-shortest","tmp_"+o],stdin=subprocess.PIPE)
        for i in range(s.N): p.stdin.write(s.frame(i).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename("tmp_"+o,o); os.remove(o+".wav"); print(o,round(s.D,1),os.path.getsize(o))
