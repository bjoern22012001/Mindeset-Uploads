import math, random
import cairocffi as cairo
W, H = 1080, 1920
def hx(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2],16)/255, int(h[2:4],16)/255, int(h[4:6],16)/255, a)
INK='#15171C'; WHITE='#FFFFFF'; RED='#E5352B'; GOLD='#FFC93C'; GREEN='#1E6B5A'; DGREEN='#164F43'
WOOD='#B4703A'; DWOOD='#7E4A24'; FLOOR='#D99A5B'; MINT='#8FD6BE'; NAVY='#17264A'; SKY='#24396B'
PINK='#FF8FA3'; BLUE='#4C8DFF'; NOTE='#FFB36B'; LIME='#37B26C'; GREY='#8C93A3'; ICE='#E8F0FF'
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ease(x): x=cl(x); return x*x*(3-2*x)
def out(x): x=cl(x); return 1-(1-x)**3
def pop(t,t0,d=.32):
    x=cl((t-t0)/d)
    if x<=0: return 0.
    k=1.9; y=x-1; return y*y*((k+1)*y+k)+1
def lerp(a,b,x): return a+(b-a)*x
def col(c,h,a=1.0): c.set_source_rgba(*hx(h,a))
def stroke(c,w=9,h=INK):
    c.set_line_width(w); col(c,h); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
def fs(c,fill,w=9,ink=INK,a=1.0):
    col(c,fill,a)
    if w: c.fill_preserve(); stroke(c,w,ink)
    else: c.fill()
def rrp(c,x,y,w,h,r):
    r=min(r,w/2,h/2); c.new_sub_path()
    c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2)
    c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def rr(c,x,y,w,h,r,fill,lw=9,a=1.0):
    if w<=0 or h<=0: return
    rrp(c,x,y,w,h,r); fs(c,fill,lw,a=a)
def rect(c,x,y,w,h,fill,a=1.0): c.rectangle(x,y,w,h); col(c,fill,a); c.fill()
def circ(c,x,y,r,fill,lw=9,a=1.0): c.new_sub_path(); c.arc(x,y,r,0,2*math.pi); fs(c,fill,lw,a=a)
def poly(c,pts,fill,lw=9,close=True,a=1.0):
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    if close: c.close_path()
    fs(c,fill,lw,a=a)
def line(c,pts,w,h):
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    stroke(c,w,h)
def glow(c,x,y,r,h,a):
    g=cairo.RadialGradient(x,y,0,x,y,r); q=hx(h); g.add_color_stop_rgba(0,q[0],q[1],q[2],a); g.add_color_stop_rgba(1,q[0],q[1],q[2],0)
    c.set_source(g); c.rectangle(x-r,y-r,2*r,2*r); c.fill()
def vgrad(c,y0,y1,a,b):
    g=cairo.LinearGradient(0,y0,0,y1); g.add_color_stop_rgba(0,*hx(a)); g.add_color_stop_rgba(1,*hx(b)); c.set_source(g); c.rectangle(-300,y0,W+600,y1-y0); c.fill()
def font(c,f,s,b=False): c.select_font_face(f,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if b else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(s)
def tw(c,s,f,size,b=False): font(c,f,size,b); return c.text_extents(s)[4]
def text(c,s,x,y,size,fill,f='Anton',b=False,align='c',ol=0,olc=INK,maxw=None):
    font(c,f,size,b); w=c.text_extents(s)[4]
    if maxw and w>maxw: size*=maxw/w; font(c,f,size,b); w=c.text_extents(s)[4]
    x0=x-w/2 if align=='c' else (x-w if align=='r' else x)
    c.new_path(); c.move_to(x0,y); c.text_path(s)
    if ol:
        c.set_line_width(ol*2); col(c,olc); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    col(c,fill); c.fill(); return w
class at:
    def __init__(s,c,x,y,sc=1.,rot=0.,sy=None): s.a=(c,x,y,sc,rot,sc if sy is None else sy)
    def __enter__(s):
        c,x,y,sc,rot,sy=s.a; c.save(); c.translate(x,y); c.rotate(rot); c.scale(sc if abs(sc)>1e-4 else 1e-4, sy if abs(sy)>1e-4 else 1e-4)
    def __exit__(s,*a): s.a[0].restore()

def ik(S,T,l1,l2,bend):
    dx,dy=T[0]-S[0],T[1]-S[1]; d=math.hypot(dx,dy) or 1e-3
    m=(l1+l2)*.999
    if d>m: T=(S[0]+dx/d*m,S[1]+dy/d*m); dx,dy=T[0]-S[0],T[1]-S[1]; d=m
    a=math.acos(cl((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1)); b=math.atan2(dy,dx)+a*bend
    return (S[0]+math.cos(b)*l1,S[1]+math.sin(b)*l1),T


STYLE='kasse'; HAND=RED
LED='#7CFFD0'
def kopf_kasse(c,t,face,look,bk):
    """Kalles Kopf: rote Registrierkasse, LED-Augen, Kassenbon als Tolle."""
    sw=math.sin(t*2.6)*7
    # Bon-Tolle
    c.new_path(); c.move_to(-34,-96); c.curve_to(-44,-150,-30+sw,-196,26+sw,-200); c.curve_to(70+sw,-202,92+sw,-172,74+sw,-150)
    c.curve_to(66+sw,-164,44+sw,-168,36+sw,-150); c.curve_to(26,-130,30,-112,32,-96); c.close_path(); fs(c,WHITE,9)
    for i,(a,b) in enumerate(((-18,14),(-16,16),(-8,20))): line(c,[(a+sw*.4*i/2,-116-i*20),(b+sw*.4*i/2,-116-i*20)],6,GREY)
    # Kurbel
    line(c,[(112,10),(146,10),(146,-34)],24,INK); line(c,[(112,10),(146,10),(146,-34)],9,'#C9D1DE'); circ(c,146,-48,19,GOLD,8)
    # Gehäuse
    c.new_path(); c.move_to(-98,-98); c.line_to(98,-98); c.curve_to(112,-98,116,-90,118,-78); c.line_to(128,74); c.curve_to(129,94,118,102,102,102); c.line_to(-102,102); c.curve_to(-118,102,-129,94,-128,74); c.line_to(-118,-78); c.curve_to(-116,-90,-112,-98,-98,-98); c.close_path(); fs(c,RED,10)
    rrp(c,-84,-90,168,9,4); col(c,WHITE,.35); c.fill()
    rr(c,-102,-72,204,92,20,'#0C2B2A',8)
    lx,ly=look[0]*13,look[1]*8
    for sx in(-1,1):
        ex=sx*44+lx; ey=-26+ly
        if bk or face=='sleep': line(c,[(ex-19,ey+6),(ex+19,ey+6)],11,LED)
        elif face=='evil': text(c,'€',ex,ey+27,74,LED)
        elif face=='wink' and sx>0: line(c,[(ex-17,ey-12),(ex+9,ey),(ex-17,ey+12)],11,LED)
        elif face=='grin': c.new_path(); c.arc(ex,ey+14,22,math.pi*1.08,math.pi*1.92); stroke(c,13,LED)
        elif face in('wow','shock'): c.new_path(); c.arc(ex,ey,25,0,7); col(c,LED); c.fill(); c.new_path(); c.arc(ex,ey,10,0,7); col(c,'#0C2B2A'); c.fill()
        elif face=='smirk': rrp(c,ex-17,ey-8,34,30,10); col(c,LED); c.fill(); line(c,[(ex-21,ey-16+(5 if sx>0 else 0)),(ex+21,ey-16+(0 if sx>0 else 5))],8,LED)
        elif face=='flat': rrp(c,ex-19,ey-7,38,16,6); col(c,LED); c.fill()
        elif face=='sad': rrp(c,ex-14,ey-12,28,36,12); col(c,LED); c.fill(); line(c,[(ex-20,ey-18-sx*5),(ex+20,ey-18+sx*5)],8,LED)
        else: rrp(c,ex-15,ey-22,30,46,14); col(c,LED); c.fill()
    # Mund: Tasten als Zähne
    if face in('grin','evil','wink'):
        rr(c,-70,34,140,50,16,INK,0)
        for i in range(4): rr(c,-60+i*31,42,26,33,6,GOLD if i==2 else WHITE,0)
    elif face in('wow','shock'): rr(c,-28,34,56,52,22,INK,0); rr(c,-16,62,32,17,8,'#FF8FA3',0)
    elif face=='smirk': c.new_path(); c.move_to(-34,64); c.curve_to(-8,74,22,68,46,44); stroke(c,11)
    elif face=='flat': line(c,[(-34,60),(34,60)],11,INK)
    elif face=='sad': c.new_path(); c.arc(0,88,34,math.pi*1.2,math.pi*1.8); stroke(c,11)
    else: c.new_path(); c.arc(0,30,44,math.pi*.18,math.pi*.82); stroke(c,11)
def kopf_schnauz(c,t,face,look,bk):
    """Alternative: Schnauzbart, Riesennase, Pudelmütze."""
    SK='#FFC7A1'; OR='#FF7A1F'
    for sx in(-1,1): circ(c,sx*98,4,24,SK,9)
    rr(c,-96,-96,192,200,86,SK,10)
    c.new_path(); c.move_to(-106,-44); c.curve_to(-116,-150,-60,-206,10,-214); c.curve_to(76,-206,116,-150,106,-44); c.close_path(); fs(c,'#2E4FA8',10)
    circ(c,16,-222,30,GOLD,9); rr(c,-118,-74,236,44,20,GOLD,9)
    lx,ly=look[0]*14,look[1]*9
    for sx in(-1,1):
        ex=sx*38+lx; ey=-4+ly
        if bk or face=='sleep': line(c,[(ex-14,ey+4),(ex+14,ey+4)],9,INK)
        elif face=='wink' and sx>0: c.new_path(); c.arc(ex,ey+8,16,math.pi*1.1,math.pi*1.9); stroke(c,9)
        else: circ(c,sx*38,-4,25 if face in('wow','shock') else 21,WHITE,7); c.new_path(); c.arc(ex,ey,10,0,7); col(c,INK); c.fill()
    d={'evil':14,'smirk':8,'sad':-12}.get(face,0); u=-10 if face in('wow','shock') else 0
    for sx in(-1,1): line(c,[(sx*62,-26+u-d*.3),(sx*16,-26+u+d)],15,INK)
    if face in('grin','evil','wink'): c.new_path(); c.arc(0,62,36,0,math.pi); c.close_path(); fs(c,WHITE,8)
    elif face in('wow','shock'): circ(c,0,82,17,'#8E1F1B',8)
    b=math.sin(t*3)*3
    c.new_path(); c.move_to(0,38); c.curve_to(40,30,92,50,118,18+b); c.curve_to(116,80,50,96,0,66); c.curve_to(-50,96,-116,80,-118,18+b); c.curve_to(-92,50,-40,30,0,38); c.close_path(); fs(c,OR,9)
    c.save(); c.scale(1.25,1); circ(c,0,28,27,'#FF9E86',8); c.restore()

def figure(c,x,y,s=1.,t=0.,lh=(-95,-190),rh=(95,-190),lf=(-42,0),rf=(42,0),face='smile',look=(0,0),body=WHITE,
           tie=True,lean=0.,bob=0.,blink=True,hat=None,scarf=None,bl=1,br=-1,headtilt=0.,flip=1,legs=True,hands_only=None):
    """Feet at (x,y). Hand/foot targets in local units."""
    c.save(); c.translate(x,y); c.scale(s*flip,s)
    hip=(lean*.3,-178+bob); sh=(lean*.75,-322+bob); hd=(lean*1.05+headtilt*60,-452+bob)
    limbs=[]
    if legs:
        for f,bd in((lf,1),(rf,-1)):
            k,e=ik((hip[0]+(-12 if f is lf else 12),hip[1]),f,96,96,-bd*.9 if abs(f[0])<1e9 else 1); limbs.append([(hip[0],hip[1]),k,e])
            foot=(e[0]+(20 if f[0]>=hip[0] else -20),e[1]); limbs[-1].append(foot)
    arms=[]
    for h_,bd in((lh,bl),(rh,br)):
        el,e=ik(sh,h_,92,92,bd); arms.append([sh,el,e])
    LW=36
    def pas(extra,color):
        for p in limbs: line(c,p,LW+extra,color)
        line(c,[hip if legs else (hip[0],20),(sh[0],sh[1]+6)],62+extra,color)
        for p in arms: line(c,p,LW-4+extra,color)
        hc=(HAND if tie and color!=INK else color)
        for p in arms: c.new_path(); c.arc(p[2][0],p[2][1],27+extra/2,0,7); col(c,hc); c.fill()
        if tie and legs:
            for p in limbs: line(c,p[2:],LW+4+extra,hc)
    pas(17,INK); pas(0,body)
    if tie:
        poly(c,[(sh[0]-17,sh[1]-8),(sh[0]+17,sh[1]-8),(sh[0]+9,sh[1]+16),(sh[0]-9,sh[1]+16)],GOLD,6)
        poly(c,[(sh[0]-9,sh[1]+16),(sh[0]+9,sh[1]+16),(sh[0]+20-lean*.2,sh[1]+86),(sh[0]-lean*.25,sh[1]+112),(sh[0]-20-lean*.25,sh[1]+86)],GOLD,6)
    if scarf:
        rr(c,sh[0]-46,sh[1]-34,92,36,18,scarf,7); rr(c,sh[0]+14,sh[1]-12,30,86,12,scarf,7)
    c.save(); c.translate(*hd); c.rotate(headtilt)
    if tie:
        c.translate(0,-8); (kopf_kasse if STYLE=='kasse' else kopf_schnauz)(c,t,face,look,blink and (t*0.37+x*.001)%1<.035); c.restore(); c.restore(); return
    circ(c,0,0,100,body,9)
    # face
    lx,ly=look[0]*20,look[1]*16
    bk = blink and (t*0.37+x*.001)%1<.035
    for sx in(-1,1):
        ex=sx*34+lx; ey=-12+ly
        if bk or face=='sleep': line(c,[(ex-13,ey+4),(ex+13,ey+4)],8,INK)
        elif face=='wink' and sx>0: c.new_path(); c.arc(ex,ey+8,15,math.pi*1.1,math.pi*1.9); stroke(c,8)
        else:
            c.save(); c.translate(ex,ey); c.scale(.72,1.); c.new_path(); c.arc(0,0,22 if face in('wow','shock') else 19,0,7); c.restore(); col(c,INK); c.fill()
            c.new_path(); c.arc(ex+4,ey-7,5.5,0,7); col(c,WHITE); c.fill()
        by=ey-38-(12 if face in('wow','shock') else 0)
        if face in('smirk','wink','evil'): line(c,[(ex-18,by+(sx<0)*2+(10 if sx>0 else -4)*(1 if face=='evil' else .4)),(ex+18,by+(-4 if sx>0 else 10)*(1 if face=='evil' else .4))],8,INK)
        elif face=='sad': line(c,[(ex-17,by+(8 if sx<0 else -4)),(ex+17,by+(-4 if sx<0 else 8))],8,INK)
        elif face!='sleep': c.new_path(); c.arc(ex,by+16,22,math.pi*1.25,math.pi*1.75); stroke(c,8)
    mx,my=lx*.8,36+ly*.7
    if face in('smile','sleep'): c.new_path(); c.arc(mx,my-16,34,math.pi*.2,math.pi*.8); stroke(c,8)
    elif face in('grin','wink','evil'):
        c.new_path(); c.arc(mx,my-8,38,0,math.pi); c.close_path(); fs(c,WHITE if face!='grin' else '#8E1F1B',8)
        if face=='grin': c.new_path(); c.rectangle(mx-31,my-5,62,12); col(c,WHITE); c.fill()
    elif face in('wow','shock'): c.save(); c.translate(mx,my+4); c.scale(.8,1); c.new_path(); c.arc(0,0,21,0,7); c.restore(); fs(c,'#8E1F1B',8)
    elif face=='smirk': c.new_path(); c.move_to(mx-26,my+4); c.curve_to(mx-6,my+14,mx+16,my+8,mx+30,my-10); stroke(c,8)
    elif face=='flat': line(c,[(mx-24,my),(mx+24,my)],8,INK)
    elif face=='sad': c.new_path(); c.arc(mx,my+24,28,math.pi*1.2,math.pi*1.8); stroke(c,8)
    if hat:
        c.new_path(); c.arc(0,-62,86,math.pi,0); c.close_path(); fs(c,hat,9); rr(c,-100,-92,200,38,19,WHITE,8); circ(c,0,-156,22,WHITE,8)
    c.restore(); c.restore()

def voucher(c,x,y,w,rot=0.,val='50 €',fill=GOLD,dust=0.,title='GUTSCHEIN'):
    k=w/400.
    with at(c,x,y,k,rot):
        c.new_path(); c.move_to(-200,-105); c.line_to(200,-105); c.line_to(200,-28); c.arc_negative(200,0,28,-math.pi/2,math.pi/2); c.line_to(200,105); c.line_to(-200,105); c.line_to(-200,28); c.arc_negative(-200,0,28,math.pi/2,-math.pi/2); c.close_path()
        fs(c,fill,9)
        rect(c,-118,-100,34,200,RED);
        for sx in(-1,1): c.new_path(); c.move_to(-101,-4); c.curve_to(-101+sx*18,-60,-101+sx*70,-52,-101+sx*52,-8); c.close_path(); fs(c,RED,6)
        circ(c,-101,-4,14,RED,6)
        text(c,title,58,-32,48,INK,maxw=230); text(c,val,58,66,92,INK,maxw=230)
        if dust:
            rnd=random.Random(int(x+y));
            for _ in range(16): c.new_path(); c.arc(rnd.uniform(-180,180),rnd.uniform(-90,90),rnd.uniform(8,26),0,7); col(c,'#B9B4A8',.5*dust); c.fill()
def note(c,x,y,w,rot=0.):
    with at(c,x,y,w/200.,rot):
        rr(c,-100,-52,200,104,10,NOTE,8); rr(c,-82,-36,164,72,8,'#FFCB96',0); text(c,'50 €',0,24,58,'#8A3D0A')
def coin(c,x,y,r,sq=1.):
    c.save(); c.translate(x,y); c.scale(max(.12,abs(sq)),1); circ(c,0,0,r,GOLD,7); text(c,'€',0,r*.46,r*1.25,'#9A6500'); c.restore()
def cup(c,x,y,s,steam=None,cake=False):
    with at(c,x,y,s):
        c.new_path(); c.arc(62,-42,30,-1.4,1.5); stroke(c,24); c.new_path(); c.arc(62,-42,30,-1.4,1.5); stroke(c,9,WHITE)
        c.new_path(); c.move_to(-62,-92); c.line_to(62,-92); c.curve_to(62,-20,44,0,20,0); c.line_to(-20,0); c.curve_to(-44,0,-62,-20,-62,-92); c.close_path(); fs(c,WHITE,9)
        c.save(); c.translate(0,-90); c.scale(1,.22); c.new_path(); c.arc(0,0,54,0,7); c.restore(); col(c,'#6B3A1C'); c.fill()
        rr(c,-84,-4,168,16,8,ICE,7)
        if steam is not None:
            for i in(-1,0,1):
                c.new_path()
                for j in range(9):
                    yy=-112-j*9; xx=i*26+math.sin(j*.8+steam*4+i)*9
                    c.line_to(xx,yy)
                c.set_line_width(8); col(c,WHITE,.75); c.stroke()
def pill(c,s,x,y,bg=INK,fg=WHITE,size=36,a=1.):
    w=tw(c,s,'Poppins',size,True)+52; rr(c,x-w/2,y-size*.95,w,size*1.75,30,bg,0,a); text(c,s,x,y+size*.28,size,fg,'Poppins',True)
def snow(c,t,n=70,seed=3,a=.95,y1=1920):
    r=random.Random(seed); col(c,WHITE,a)
    for i in range(n):
        x=r.uniform(-60,1140); sp=r.uniform(110,260); rr_=r.uniform(4,11); y=(r.uniform(0,y1)+sp*t)%(y1+40)-20
        c.new_path(); c.arc(x+math.sin(t*1.3+i)*26,y,rr_,0,7); c.fill()
def fmt(n): return f"{int(n):,}".replace(',','.')
