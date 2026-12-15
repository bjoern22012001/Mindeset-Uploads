import sys,json,subprocess,os
from lib import *
import scenes as S
FPS=30
M={'fünfzig':'50','zweihundert':'200','zehntausend':'10.000','achtundfünfzig':'58','zweitausendneunundzwanzig':'2029','zwanzig':'20','tausend':'1.000'}
def caps():
    ws=[w for w in json.load(open('words.json'))['words'] if not (w['text'].startswith('[') or w['text'].endswith(']'))]
    gs=[];g=[]
    for w in ws:
        raw=w['text']; core=raw.rstrip('.,:?'); p=raw[len(core):]; tx=M.get(core.lower(),core)+(p if p in('?',) else '')
        if g and (len(g)>=3 or len(' '.join(q[0] for q in g))+len(tx)>17): gs.append(g); g=[]
        g.append((tx,w['start'],w['end']))
        if p: gs.append(g); g=[]
    if g: gs.append(g)
    return gs
CAP=caps()
def draw_caps(c,t):
    for i,g in enumerate(CAP):
        a=g[0][1] if i else 0; b=CAP[i+1][0][1] if i+1<len(CAP) else S.DUR
        if a-.02<=t<b-.02:
            if t>g[-1][2]+.6: return
            size=92; gap=24
            ws=[tw(c,w[0],'Poppins',size,True) for w in g]; tot=sum(ws)+gap*(len(g)-1)
            if tot>800: size*=800/tot; ws=[x*800/tot for x in ws]; gap*=800/tot; tot=800
            k=.86+.14*out((t-a+.02)/.1)
            with at(c,540,1462,k):
                x=-tot/2
                for j,w in enumerate(g):
                    on=w[1]-.02<=t<(g[j+1][1]-.02 if j+1<len(g) else 1e9)
                    text(c,w[0],x,0,size,GOLD if on else WHITE,'Poppins',True,'l',ol=11); x+=ws[j]+gap
            return
def frame(c,t):
    idx=max(i for i,s in enumerate(S.SC) if s[0]<=t+1e-6); t0,f=S.SC[idx]; u=t-t0
    t1=S.SC[idx+1][0] if idx+1<len(S.SC) else S.DUR
    z=1+.045*(1-out(u/.22))*(idx>0)+.025*u/(t1-t0)
    c.save(); c.translate(540,900); c.scale(z,z); c.translate(-540,-900); f(c,t); c.restore()
    draw_caps(c,t)
def surf():
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(s); c.set_antialias(cairo.ANTIALIAS_GOOD); return s,c
if __name__=='__main__':
    if sys.argv[1]=='still':
        import numpy as np,cv2
        ims=[]
        for a in sys.argv[3:]:
            s,c=surf(); frame(c,float(a)); s.flush(); ims.append(np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)[:,:,:3].copy())
        if len(ims)==1: cv2.imwrite(sys.argv[2],ims[0],[1,93])
        else:
            n=5; sm=[cv2.resize(i,(378,672),interpolation=cv2.INTER_AREA) for i in ims]
            while len(sm)%n: sm.append(sm[0]*0)
            cv2.imwrite(sys.argv[2],np.vstack([np.hstack(sm[i:i+n]) for i in range(0,len(sm),n)]),[1,90])
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','18','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o+'.tmp.mp4'],stdin=subprocess.PIPE)
        s,c=surf()
        for i in range(a,b):
            frame(c,i/FPS); s.flush(); p.stdin.write(bytes(s.get_data()))
        p.stdin.close()
        if p.wait()==0: os.rename(o+'.tmp.mp4',o)
