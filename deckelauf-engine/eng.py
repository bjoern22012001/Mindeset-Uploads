import cv2, numpy as np, json, os, math, subprocess
from PIL import Image, ImageDraw, ImageFont
W,H,FPS = 1920,1080,24; GF="/usr/share/fonts/truetype/google-fonts/Poppins-"
OR=(255,122,40); WH=(244,245,247); TE=(40,190,200); RD=(240,70,60); GR=(90,205,120); DK=(14,18,24)
def F(sz,w="Bold"): return ImageFont.truetype(GF+w+".ttf",sz)
def ease(x): x=max(0.,min(1.,x)); return 1-(1-x)**3
def smooth(x): x=max(0.,min(1.,x)); return x*x*(3-2*x)
_cache={}
def load(p):
    if p not in _cache:
        if len(_cache)>140: _cache.clear()
        _cache[p]=cv2.imread(p)
        if _cache[p] is None: raise FileNotFoundError(p)
    return _cache[p]
N={}
def src(name,t,mode="loop",speed=1.,off=0.):
    """name: 'n5' Sequenz, 's1' Standbild, 'fr' Probevideo-Bilder"""
    R="r/"
    if name=="fr": i=int((off+t*speed)*FPS); return load(f"fr/{max(0,min(658,i)):05d}.jpg")
    if os.path.exists(R+name+".jpg"): return load(R+name+".jpg")
    if name not in N: N[name]=len([x for x in os.listdir(R+name) if x[0]!="t"])
    i=int(round((off+t*speed)*FPS+1e-6)); n=N[name]; i=i%n if mode=="loop" else max(0,min(n-1,i)); return load(f"{R}{name}/{i:04d}.jpg")
def view(img,z,cx,cy,rot=0.):
    """z Zoom, cx/cy Bildmitte 0..1 -> 1920x1080, Matrix fuer Anker"""
    h,w=img.shape[:2]; k=W/w*z; hw=.5/z; 
    if not rot: cx=max(hw,min(1-hw,cx)); cy=max(hw,min(1-hw,cy))
    a=math.radians(rot); c,s=math.cos(a)*k,math.sin(a)*k; px,py=cx*w,cy*h
    M=np.array([[c,-s,W/2-c*px+s*py],[s,c,H/2-s*px-c*py]],np.float32)
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_CUBIC if k>1.01 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),M,(w,h)
def anchor(M,wh,ax,ay): x,y=ax*wh[0],ay*wh[1]; return M[0,0]*x+M[0,1]*y+M[0,2],M[1,0]*x+M[1,1]*y+M[1,2]
def blend(fr,sp,x,y,al):
    """sp: RGBA np (BGR+A vormultipliziert float? nein uint8), Mitte x,y"""
    if al<=.003: return
    h,w=sp.shape[:2]; x0=int(round(x-w/2)); y0=int(round(y-h/2)); X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(W,x0+w),min(H,y0+h)
    if X1<=X0 or Y1<=Y0: return
    s=sp[Y0-y0:Y1-y0,X0-x0:X1-x0]; a=(s[:,:,3:4].astype(np.uint16)*int(al*256)>>8).astype(np.uint16); r=fr[Y0:Y1,X0:X1]
    fr[Y0:Y1,X0:X1]=((s[:,:,:3].astype(np.uint16)*a+r.astype(np.uint16)*(255-a)+127)//255).astype(np.uint8)
def toSp(im): a=np.array(im); return a[:,:,[2,1,0,3]].copy()
_sp={}
def memo(f):
    def g(*a,**k):
        q=(f.__name__,a,tuple(sorted(k.items())))
        if q not in _sp:
            if len(_sp)>400: _sp.clear()
            _sp[q]=f(*a,**k)
        return _sp[q]
    return g
def tw(t,f): b=f.getbbox(t); return b[2]-b[0]
@memo
def pill(txt,size=46,col=OR,fg=WH,bg=DK,pad=30,icon=None):
    f=F(size); w=int(f.getlength(txt))+2*pad+(size+14 if icon else 0); h=int(size*1.75); im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((2,2,w-3,h-3),20,fill=(*bg,238),outline=(*col,255),width=4)
    x=pad
    if icon: ic(d,icon,x+size/2-4,h/2,size*.42); x+=size+14
    d.text((x,h/2+2),txt,font=f,fill=(*fg,255),anchor="lm"); return toSp(im)
def ic(d,k,x,y,r):
    if k=="ok": d.line([(x-r,y),(x-r*.25,y+r*.75),(x+r,y-r*.8)],fill=(*GR,255),width=int(r*.42),joint="curve")
    if k=="no": d.line((x-r*.8,y-r*.8,x+r*.8,y+r*.8),fill=(*RD,255),width=int(r*.42)); d.line((x-r*.8,y+r*.8,x+r*.8,y-r*.8),fill=(*RD,255),width=int(r*.42))
@memo
def text(txt,size,col=WH,w="Bold",stroke=8,align="center"):
    f=F(size,w); d0=ImageDraw.Draw(Image.new("RGBA",(8,8))); b=d0.multiline_textbbox((0,0),txt,font=f,stroke_width=stroke,align=align,spacing=size*.15); im=Image.new("RGBA",(int(b[2]-b[0]+20),int(b[3]-b[1]+20)),(0,0,0,0)); ImageDraw.Draw(im).multiline_text((10-b[0],10-b[1]),txt,font=f,fill=(*col,255),stroke_width=stroke,stroke_fill=(10,13,18,255),align=align,spacing=size*.15); return toSp(im)
def line(fr,p,q,col,w,al):
    if al<=.01: return
    x0,y0=int(min(p[0],q[0])-w-12),int(min(p[1],q[1])-w-12); x1,y1=int(max(p[0],q[0])+w+12),int(max(p[1],q[1])+w+12); x0,y0=max(0,x0),max(0,y0); x1,y1=min(W,x1),min(H,y1)
    if x1<=x0 or y1<=y0: return
    r=fr[y0:y1,x0:x1]; o=r.copy(); c=(col[2],col[1],col[0]); cv2.line(o,(int((p[0]-x0)*16),int((p[1]-y0)*16)),(int((q[0]-x0)*16),int((q[1]-y0)*16)),c,w,cv2.LINE_AA,4); cv2.circle(o,(int((p[0]-x0)*16),int((p[1]-y0)*16)),9*16,c,-1,cv2.LINE_AA,4); cv2.addWeighted(o,al,r,1-al,0,r)
def dark(fr,a): return cv2.convertScaleAbs(fr,alpha=1-a,beta=0)
def blur(fr,k=41): s=cv2.resize(fr,(480,270),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(s,(0,0),k/8),(W,H),interpolation=cv2.INTER_LINEAR)
