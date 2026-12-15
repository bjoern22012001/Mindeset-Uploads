from eng import *
from eng import _sp,_cache
WD=json.load(open("words.json")); DUR={}
for c in WD: DUR[c]=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"v/{c}.mp3"],capture_output=True,text=True).stdout)
PAUSE={"01":[(4.62,.25),(7.6,.35),(20.55,.35),(27.85,.45)],"02":[(20.35,.35),(26.0,.15)],"03":[(18.75,.35),(31.65,.3),(48.35,.2)],"04":[(10.05,.45),(17.05,.25),(34.75,.2),(46.2,.5),(47.95,.5),(49.1,1.1),(50.3,1.0),(51.7,1.2),(53.1,1.7),(53.9,1.5)],"05":[(5.75,.2),(14.25,.35),(34.2,.3)],"06":[(10.0,.2),(18.25,.4),(34.5,.2),(43.75,.35)],"07":[(12.15,.4),(27.8,.3),(33.45,.4),(45.4,.3),(57.3,.25),(60.3,.45)],"08":[(13.5,.45),(27.85,.35)],"09":[(4.55,.3),(19.95,.4),(37.45,.3)],"10":[(1.85,.3),(7.15,.35),(12.65,.35),(23.75,.5),(30.2,.2),(38.2,.35)]}
GAP={"01":1.5,"02":.6,"03":.8,"04":.9,"05":.7,"06":.7,"07":.9,"08":.7,"09":.8}
OFF={}; _t=.35
for c in sorted(WD): OFF[c]=_t; _t+=DUR[c]+sum(p for _,p in PAUSE.get(c,[]))+GAP.get(c,0)
SPEND=_t; END=SPEND+10.5
def G(c,t): return OFF[c]+t+sum(p for x,p in PAUSE.get(c,[]) if t>=x-1e-6)
CL=[]; OV=[]
def K(c,t,fn): CL.append((G(c,t) if c else t,fn))
def S(name,z=(1.,1.06),c0=(.5,.5),c1=None,mode="loop",sp=1.,off=0.,rot=None,fx=None):
    c1=c1 or c0
    def f(t,D):
        e=smooth(t/D); img=src(name,t,mode,sp,off); r=rot(t) if rot else 0.; zz=z[0]+(z[1]-z[0])*e
        fr,M,wh=view(img,zz,c0[0]+(c1[0]-c0[0])*e,c0[1]+(c1[1]-c0[1])*e,r)
        if fx: fr=fx(fr,t,D)
        return fr,M,wh
    return f
def L(c,t0,t1,txt,a=None,d=(0,0),icon=None,col=OR,size=46,c1=None):
    """Schild; a=Anker im Quellbild, d=Versatz Pixel; ohne a: d=absolute Position"""
    OV.append((G(c,t0),G(c1 or c,t1),"lab",dict(txt=txt,a=a,d=d,icon=icon,col=col,size=size)))
def Tx(c,t0,t1,txt,pos,size=90,col=WH,c1=None): OV.append((G(c,t0),G(c1 or c,t1),"txt",dict(txt=txt,pos=pos,size=size,col=col)))
def Fn(c,t0,t1,f,c1=None): OV.append((G(c,t0),G(c1 or c,t1),"fn",dict(f=f)))
def nid(M,wh): return np.array([[0,0,0],[0,0,0]],np.float32),(1,1)
I0=(np.zeros((2,3),np.float32),(1,1))
# ---------- Vollbild-Grafiken ----------
def bg(name,t=0.,dk=.62,off=0.):
    q=("bg",name,off,dk)
    if q not in _sp: _sp[q]=dark(blur(view(src(name,0,"hold",1.,off),1.25,.5,.5)[0]),dk)
    return _sp[q].copy()
def panel(fr,x0,y0,x1,y1,al=1.,col=(60,70,84),fill=(16,20,27)):
    q=("pan",x1-x0,y1-y0,col,fill)
    if q not in _sp:
        im=Image.new("RGBA",(x1-x0,y1-y0),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle((2,2,x1-x0-3,y1-y0-3),34,fill=(*fill,240),outline=(*col,255),width=4); _sp[q]=toSp(im)
    blend(fr,_sp[q],(x0+x1)/2,(y0+y1)/2,al)
def price(t,D):
    fr=bg("fr",off=2.); e=ease(t/.35); panel(fr,460,220,1460,860,e,(90,100,116)); v=49.87+min(.13,.01*max(0,int((t-.55)/.14))) if D<3.6 or True else 50
    blend(fr,text("BETRAG",40,(150,160,172),"Medium",0),700,310,e); blend(fr,text(f"{v:.2f} €".replace(".",","),190,OR if v>=49.995 else WH,"Bold",0),960,450,e)
    blend(fr,text("LITER",40,(150,160,172),"Medium",0),670,620,e); blend(fr,text(f"{v/1.739:.2f}".replace(".",","),120,(190,198,208),"Bold",0),960,730,e); return fr,*I0
def cost(ext=True,tx=2.2):
    def f(t,D):
        fr=bg("k4",dk=.68); e=ease(t/.4); blend(fr,text("Neuer Aktivkohlefilter" if ext=="f" else "Mögliche Rechnung",54,(190,198,208),"Medium",0),960,300,e); blend(fr,text("mehrere 100 €",150,WH,"Bold",0),960,470+40*(1-e),e)
        e2=ease((t-tx)/.35)
        if e2>0: blend(fr,text("im Extremfall: über 1.000 €",96,RD,"Bold",0),960,690+40*(1-e2),e2)
        return fr,*I0
    return f
def venturi(t,D):
    fr=bg("n5",dk=.6); e=ease(t/.4); blend(fr,text("Venturi-Effekt",170,OR,"Bold",0),960,400+30*(1-e),e); e2=ease((t-.7)/.4); blend(fr,text("Schneller  =  weniger Druck",80,WH,"Medium",0),960,590,e2); e3=ease((t-2.0)/.4); blend(fr,text("nach Giovanni Battista Venturi, italienischer Physiker",44,(185,193,204),"Regular",0),960,730,e3); return fr,*I0
def strawS():
    k=2; im=Image.new("RGBA",(900*k,900*k),(0,0,0,0)); d=ImageDraw.Draw(im); q=lambda *a:tuple(int(v*k) for v in a)
    d.polygon(q(250,330,650,330,600,860,300,860),fill=(150,175,195,60)); d.polygon(q(264,480,636,480,598,850,302,850),fill=(28,150,160,235)); d.line(q(250,330,300,860,600,860,650,330),fill=(214,222,230,255),width=10*k,joint="curve")
    return im.resize((900,900),Image.LANCZOS)
def straw(t,D):
    if "straw" not in _sp:
        _sp["straw"]=toSp(strawS()); im=Image.new("RGBA",(200,1500),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((50,10,150,1490),30,fill=(255,122,40,255)); d.rounded_rectangle((72,10,128,1490),20,fill=(60,30,20,255)); _sp["str"]=toSp(im.resize((80,600),Image.LANCZOS).rotate(-9,expand=True,resample=Image.BICUBIC))
        im=Image.new("RGBA",(760,260),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((-80,60,520,200),70,fill=(232,178,142,255)); d.rounded_rectangle((430,80,512,180),40,fill=(248,214,190,255)); _sp["fin"]=toSp(im.resize((570,195),Image.LANCZOS)) 
    fr=bg("s5",dk=.7); up=60*smooth((t-1.6)/.6); blend(fr,_sp["straw"],760,600,1.); blend(fr,_sp["str"],805,430-up*4.85,1.)
    x=ease((t-2.0)/.4)
    if x>0: blend(fr,_sp["fin"],508+190*(x-1)+190,486,x)
    e=ease((t-.2)/.4); blend(fr,text("Strohhalm",80,OR,"Bold",0),1380,390,e); e=ease((t-2.2)/.4); blend(fr,text("Finger drauf:\nnichts kommt nach",64,WH,"Medium",0,"center"),1380,570,e); return fr,*I0
def rows(title,its,bgn="s1",y0=390,dy=150,size=62,dk=.7,off=0.):
    def f(t,D):
        fr=bg(bgn,dk=dk,off=off); 
        if title: blend(fr,text(title,66,(190,198,208),"Medium",0),960,220,ease(t/.35))
        for i,(tt,tx,ico,col) in enumerate(its):
            e=ease((t-tt)/.35)
            if e>0: blend(fr,pill(tx,size,col,icon=ico),960+60*(1-e),y0+i*dy,e)
        return fr,*I0
    return f
def eich(t,D):
    fr=bg("k1",dk=.66); e=ease(t/.4); panel(fr,380,200,1540,880,e,(120,130,145),(236,238,240)); blend(fr,text("Info 170",44,(110,118,128),"Medium",0),560,290,e); blend(fr,text("Mehr getankt,\nals in den Tank passt",88,(24,30,38),"Bold",0,"center"),960,480,e); e2=ease((t-1.0)/.4); blend(fr,text("50-Liter-Tank: tatsächlich rund 60 Liter",44,(200,80,20),"Bold",0),960,680,e2); blend(fr,text("Quelle: Eichamt Sachsen",36,(110,118,128),"Medium",0),960,800,e); return fr,*I0
def thermo(fr,x,y,v,e,lab):
    """v 0..40 Grad"""
    q="thb"
    if q not in _sp:
        im=Image.new("RGBA",(400,1200),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((130,20,270,1000),70,fill=(230,234,238,255)); d.ellipse((60,920,340,1190),fill=(230,234,238,255)); d.rounded_rectangle((160,50,240,1000),40,fill=(40,46,56,255)); d.ellipse((95,955,305,1155),fill=(240,70,60,255)); _sp[q]=toSp(im.resize((200,600),Image.LANCZOS))
    blend(fr,_sp[q],x,y,e); h=int(60+380*v/40); cv2.rectangle(fr,(x-14,y+215-h),(x+14,y+225),(60,70,240),-1,cv2.LINE_AA); blend(fr,text(lab,74,WH,"Bold",0),x+230,y-40,e)
def earth(t,D):
    fr=bg("k1",dk=.72); e=ease(t/.35); cv2.rectangle(fr,(0,560),(W,H),(30,42,62),-1); cv2.rectangle(fr,(0,548),(W,566),(90,100,110),-1); panel(fr,330,690,1130,950,1.,(130,138,148),(24,60,66)); cv2.rectangle(fr,(352,790),(1108,930),(178,160,28),-1); blend(fr,text("Lagertank der Tankstelle",44,WH,"Medium",0),730,745,e); thermo(fr,1400,520,8,ease((t-1.2)/.4),"5–10 °C"); blend(fr,text("unter der Erde",80,OR,"Bold",0),700,330,e); return fr,*I0
def tl(t,D):
    fr=bg("h1",dk=.7); e=ease(t/.5); xs=(360,960,1560); cv2.line(fr,(360,560),(int(360+1200*smooth(t/5.8)),560),(40,122,255),10,cv2.LINE_AA)
    for x,tt,a,b in zip(xs,(0.,3.6,5.6),("1939","1943","heute"),("Idee und Prototyp","Patent","an der Tankstelle")):
        e=ease((t-tt)/.4)
        if e>0: cv2.circle(fr,(x,560),int(26*e),(40,122,255),-1,cv2.LINE_AA); blend(fr,text(a,110,WH,"Bold",0),x,420,e); blend(fr,text(b,48,(190,198,208),"Medium",0),x,680,e)
    return fr,*I0
def lampe(t,D):
    if "lamp" not in _sp:
        im=Image.new("RGBA",(1000,700),(0,0,0,0)); d=ImageDraw.Draw(im); o=(255,170,30,255); d.polygon([(250,180),(400,180),(400,130),(330,130),(330,80),(620,80),(620,130),(550,130),(550,180),(690,180),(760,260),(830,260),(830,220),(890,220),(890,480),(830,480),(830,430),(770,430),(770,540),(380,540),(290,450),(220,450),(220,520),(160,520),(160,260),(220,260),(220,330),(250,330)],fill=None,outline=o,width=34); _sp["lamp"]=toSp(im.resize((600,420),Image.LANCZOS))
    fr=bg("t3",dk=.8); blend(fr,_sp["lamp"],560,540,ease(t/.3)*(.75+.25*math.sin(t*7))); blend(fr,pill("Warnmeldung",62,(255,170,30)),1360,430,ease((t-.9)/.35)); blend(fr,pill("Motor läuft unrund",62,(255,170,30)),1360,610,ease((t-2.2)/.35)); return fr,*I0
def endc(t,D):
    fr=bg("r2",dk=.55); e=ease(t/.5); blend(fr,text("DECKEL AUF",150,OR,"Bold",6),960,170,e); blend(fr,text("Wir machen auf, was sonst zu bleibt.",52,WH,"Medium",4),960,290,ease((t-.4)/.5)); e=ease((t-.9)/.5)
    panel(fr,160,420,920,850,e,OR); panel(fr,1000,420,1760,850,e,OR); blend(fr,text("Nächste Folge:\nWasserkocher",60,WH,"Bold",0,"center"),540,635,e); blend(fr,text("Mehr Videos",60,WH,"Bold",0),1380,635,e)
    if t>D-.8: fr=dark(fr,min(1,(t-D+.8)/.8))
    return fr,*I0
exec(open("edl.py").read())
CL.sort(key=lambda x:x[0]); CL.append((END,None)); NF=int(END*FPS)
def frame(i):
    t=i/FPS; k=0
    while CL[k+1][0]<=t: k+=1
    t0,f=CL[k]; D=CL[k+1][0]-t0; fr,M,wh=f(t-t0,D); fr=np.ascontiguousarray(fr)
    if wh==(1,1) and f is not endc: z=1+.035*min(1.,(t-t0)/7.); fr=cv2.warpAffine(fr,np.array([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]],np.float32),(W,H),flags=cv2.INTER_LINEAR)
    if not fr.flags.writeable: fr=fr.copy()
    for a,b,kind,q in OV:
        if not a<=t<b: continue
        e=ease((t-a)/.32)*ease((b-t)/.22)
        if kind=="fn": fr=q["f"](fr,t-a,b-a,M,wh) ; continue
        if kind=="txt": blend(fr,text(q["txt"],q["size"],q["col"]),q["pos"][0],q["pos"][1]+26*(1-ease((t-a)/.32)),e); continue
        sp=pill(q["txt"],q["size"],q["col"],icon=q["icon"])
        if q["a"]:
            x,y=anchor(M,wh,*q["a"]); g=ease((t-a)/.32); X,Y=x+q["d"][0]*g,y+q["d"][1]*g; X=max(sp.shape[1]/2+40,min(W-40-sp.shape[1]/2,X)); Y=max(sp.shape[0]/2+40,min(H-60-sp.shape[0]/2,Y)); line(fr,(x,y),(X,Y),WH,4,e)
        else: X,Y=q["d"]
        blend(fr,sp,X,Y,e)
    if t<.5: fr=dark(fr,1-t/.5)
    return fr
if __name__=="__main__":
    import sys
    if sys.argv[1]=="info":
        print("Sprechende",SPEND,"Ende",END); [print(c,round(OFF[c],2)) for c in OFF]
    elif sys.argv[1]=="still":
        for a in sys.argv[2:]: cv2.imwrite(f"chk/{float(a):06.1f}.jpg",cv2.resize(frame(int(float(a)*FPS)),(960,540),interpolation=cv2.INTER_AREA),[1,88])
    else:
        a,b,o=int(sys.argv[2]),min(NF,int(sys.argv[3])),sys.argv[4]
        p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","19","-preset","veryfast","-pix_fmt","yuv420p",o+".tmp.mp4"],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename(o+".tmp.mp4",o)
