from lib import *
G=1270  # Bodenlinie
def cafe(c,t,warm=True,winter=True,floor=True):
    rect(c,-200,-200,W+400,G+210,GREEN)
    for i in range(-1,9): rect(c,i*150-30,-200,64,G+200,'#237563')
    glow(c,540,420,760,'#FFD98A',.34)
    rect(c,-200,G-250,W+400,250,DGREEN); rect(c,-200,G-264,W+400,16,INK)
    if floor:
        rect(c,-200,G,W+400,900,FLOOR); rect(c,-200,G-5,W+400,10,INK)
        for i in range(7): rect(c,-200,G+70+i*95,W+400,5,'#BF8145')
def window(c,x,y,w,h,t,day=False):
    rr(c,x-16,y-16,w+32,h+32,14,WOOD,9); c.save(); rrp(c,x,y,w,h,6); c.clip()
    rect(c,x,y,w,h,'#9CC9F2' if day else SKY); c.translate(x-100,y); snow(c,t,34,5,.95,h); c.restore()
    rrp(c,x,y,w,h,6); stroke(c,8); line(c,[(x+w/2,y),(x+w/2,y+h)],12,INK); line(c,[(x,y+h/2),(x+w,y+h/2)],12,INK)
def lamp(c,x,y,t):
    sw=math.sin(t*1.1+x)*.03
    with at(c,x,-40,1,sw):
        line(c,[(0,0),(0,y)],7,INK); glow(c,0,y+60,260,'#FFE29A',.5); poly(c,[(-34,y),(34,y),(84,y+74),(-84,y+74)],RED,9); circ(c,0,y+82,22,'#FFF3C4',7)
def shelf(c,x,y,w):
    for i in range(int(w//100)):
        cx=x+55+i*100
        if i%3==1: rr(c,cx-30,y-78,60,78,10,[GOLD,PINK,MINT][i%3],7); rr(c,cx-34,y-92,68,20,8,WHITE,7)
        else: cup(c,cx-6,y-9,.52)
    rr(c,x,y,w,24,6,WOOD,8)
def counter(c,x=-60,y=980,w=1200):
    rr(c,x,y+30,w,G-y+10,4,DWOOD,9)
    for i in [q for q in range(int(w//190)+1) if 26+q*190+146<w or w>1000]: rr(c,x+26+i*190,y+78,146,G-y-118,10,WOOD,7)
    rr(c,x-20,y,w+40,50,14,'#E8B27A',9)
def register(c,x,y,s,val,drawer=0.,t=0.):
    with at(c,x,y,s):
        if drawer>0:
            rr(c,-165,-70,330,66+drawer*46,10,'#3A3F4C',9)
            if drawer>.3:
                for i in range(4): rr(c,-148+i*76,-58,66,30+drawer*40,6,NOTE,6)
        rr(c,-165,-150,330,120,16,RED,9)
        for i in range(4):
            for j in range(2): rr(c,-140+i*50,-134+j*42,38,30,8,WHITE,5)
        rr(c,78,-134,66,72,10,GOLD,6)
        line(c,[(0,-150),(0,-190)],26,INK); rr(c,-170,-304,340,124,16,INK,9); rr(c,-152,-288,304,92,8,'#0E3B2E',0)
        text(c,val,0,-212,74,'#7CFFB2',maxw=284)
def street(c,t):
    vgrad(c,-200,G+40,'#101B38','#34508C'); circ(c,860,230,74,'#FFF1C4',0); glow(c,860,230,260,'#FFF1C4',.35)
    r=random.Random(8)
    for i in range(8):
        x=-120+i*170; h=r.uniform(430,760); rect(c,x,G-h,176,h,'#1C2D57')
        for k in range(5):
            for j in range(2):
                if r.random()<.45: rect(c,x+32+j*70,G-h+50+k*100,40,54,'#FFDF8C',.75)
    rect(c,-200,G-8,W+400,900,ICE); rect(c,-200,G-10,W+400,9,INK)
    for i in range(9): c.save(); c.translate(i*150-40,G+60+(i%3)*80); c.scale(1,.18); c.new_path(); c.arc(0,0,90,0,7); c.restore(); col(c,'#C9D8F5'); c.fill()
def facade(c,t):
    rr(c,130,430,820,G-430,6,'#23806B',10); rr(c,100,400,880,56,10,ICE,9)
    rr(c,220,490,640,120,18,INK,9); text(c,'KALLES CAFÉ',540,586,92,GOLD)
    glow(c,400,920,420,'#FFE29A',.5)
    rr(c,190,740,440,370,10,'#FFE7A8',10); line(c,[(410,740),(410,1110)],10,INK)
    for i in(0,1): cup(c,290+i*220,1100,.9,t)
    rr(c,700,740,190,G-740,10,WOOD,10); rr(c,726,772,138,210,8,'#FFE7A8',8); circ(c,722,1040,12,GOLD,6)
    n=9; w=820/n
    for i in range(n):
        x=130+i*w; c.new_path(); c.move_to(x,640); c.line_to(x+w,640); c.line_to(x+w,722); c.arc(x+w/2,722,w/2,0,math.pi); c.close_path(); fs(c,RED if i%2==0 else WHITE,8)
def sign(c,x,y,s,t,show=1.,writing=True):
    with at(c,x,y,s):
        line(c,[(-120,0),(-92,-380)],30,INK); line(c,[(120,0),(92,-380)],30,INK); line(c,[(-120,0),(-92,-380)],14,WOOD); line(c,[(120,0),(92,-380)],14,WOOD)
        rr(c,-165,-430,330,340,14,WOOD,10); rr(c,-145,-410,290,300,8,'#20262E',6)
        if show>0:
            with at(c,0,-262,show): text(c,'GUTSCHEINE',0,-34,60,GOLD,maxw=262); text(c,'50 €',0,90,120,WHITE)
def walk(u,sp=1.6,st=62):
    p=u*sp*2*math.pi; f=lambda q:(math.cos(q)*st, -max(0,math.sin(q))*46)
    return dict(lf=f(p),rf=f(p+math.pi),lh=(math.cos(p+math.pi)*70,-185),rh=(math.cos(p)*70,-185),bob=-abs(math.sin(p))*10)
GUEST=[('#6FB1FF','#E5352B',None),('#FFB3C1',None,'#1E6B5A'),('#FFD97A','#2E4FA8',None),('#9BE3C4',None,'#E5352B'),('#CDB4FF','#1E6B5A',None)]
def guest(c,i,x,y,s,t,**k):
    b,h,sc=GUEST[i%5]; figure(c,x,y,s,t,body=b,tie=False,hat=h,scarf=sc,**k)
def trick(c,n,t,t0,sub):
    k=pop(t,t0)
    with at(c,540,300,k,-.03):
        rr(c,-330,-118,660,190,26,RED,11); text(c,f'TRICK NR. {n}',0,32,134,WHITE)
    if sub and t>sub[1]:
        with at(c,540,452,pop(t,sub[1]),.0): w=tw(c,sub[0],'Anton',70)+70; rr(c,-w/2,-58,w,100,18,GOLD,9); text(c,sub[0],0,18,70,INK)

# ---- Szenen: f(c,t) mit absoluter Zeit ----
def s1(c,t):
    cafe(c,t); window(c,70,560,250,330,t); lamp(c,860,470,t)
    b=math.sin(t*5)*6
    for i in range(12):   # Geldregen
        r=random.Random(i*7); x=r.uniform(60,1020); y=(r.uniform(0,1200)+t*520)%1300-60
        note(c,x,y,150,math.sin(t*2+i)*.6)
    figure(c,540,1245,1.28,t,face='grin',lh=(-150,-300+b),rh=(150,-300+b),lf=(-60,0),rf=(60,0),bob=b,look=(0,.1),bl=-1,br=1)
    voucher(c,540,1245-300*1.28+b+40,620,math.sin(t*3)*.03)
    hook(c,t)
def hook(c,t):
    rot=-.035
    with at(c,540,292,1,rot):
        text(c,'WARUM LIEBEN LÄDEN',0,-34,112,WHITE,ol=13,maxw=860); text(c,'GUTSCHEINE?',0,132,176,GOLD,ol=16,maxw=860)
def s1b(c,t):
    cafe(c,t); shelf(c,370,600,320); lamp(c,900,420,t)
    figure(c,190,1120,1.05,t,face='smirk',look=(.9,.1),lh=(-100,-200),rh=(110,-200),legs=False)
    counter(c)
    n=int(cl((t-2.1)/2.2)*9)
    register(c,770,985,1.05,f'+{n*50} €',cl((t-2.2)*4)*(.8+.2*math.sin(t*20)),t)
    for i in range(9):
        q=(t-2.1-i*.24)/.45
        if 0<q<1: note(c,lerp(1150,770,out(q)),lerp(500,900,q*q),150,q*3)
    # leere Glasglocke
    c.new_path(); c.arc(465,960,115,math.pi,0); c.line_to(580,985); c.line_to(350,985); c.close_path(); col(c,WHITE,.28); c.fill_preserve(); stroke(c,8); circ(c,465,832,13,WHITE,7)
    k=pop(t,2.55)
    with at(c,400,1115,k,-.04): rr(c,-200,-66,400,118,18,WHITE,10); text(c,'VERKAUFT: 0',0,24,78,RED)
    hook(c,t)
def ext(c,t,z,cx,cy,signt=None,kx=800,**k):
    c.save(); c.translate(540,960); c.scale(z,z); c.translate(-cx,-cy)
    street(c,t); facade(c,t)
    if signt is not None:
        y=G+40-(1-out((t-signt)/.3))*500; sh=pop(t,8.62)
        if t>signt: sign(c,330,y,1.0,t,sh)
    figure(c,kx,G+60,.98,t,**k)
    c.restore(); snow(c,t,60)
def s2(c,t):
    z=lerp(.98,1.07,ease((t-4.8)/1.8)); a=-330+math.sin(t*13)*26
    ext(c,t,z,540,900,kx=560,face='grin',lh=(-95,-180),rh=(130,a-60),br=1)
def s3(c,t):
    z=lerp(1.16,1.34,ease((t-6.56)/4)); hit=abs(math.sin((t-7.3)*9))*60 if 7.3<t<8.5 else 0
    ext(c,t,z,lerp(470,420,ease((t-6.56)/4)),1010,signt=7.2,kx=620,face='grin' if t>8.6 else 'smile',look=(-.9,.2),lh=(-150,-260-hit) if t<8.6 else (-160,-300),rh=(110,-190),bl=-1)
def s4(c,t):
    u=t-10.5; street(c,t); c.save(); c.translate(250,0); facade(c,t); c.restore()
    for i in range(6):
        x=-620+i*215+u*330; guest(c,i,x,G+70+(i%2)*26,.92,t,face=['smile','grin','wow'][i%3],look=(.6,0),**{**walk(u+i*.21),'rh':(95,-250)})
        voucher(c,x+92,G-170+(i%2)*26,120,-.1)
    snow(c,t,60)
    n=int(200*ease(u/1.45));
    with at(c,290,330,1+.05*math.sin(t*22)*(u<1.45)): text(c,str(n),0,70,300,GOLD,ol=18); text(c,'VERKAUFT',0,180,92,WHITE,ol=11)
def s5(c,t):
    u=t-12.55; cafe(c,t); lamp(c,160,430,t)
    n=10000*ease((t-12.7)/1.05); sh=math.sin(t*50)*5*(t<13.75)
    figure(c,200,1140,.98,t,face='wow' if t<13.7 else 'grin',look=(.9,-.1),lh=(-60,-330),rh=(140,-330),legs=False,bl=-1,br=1)
    counter(c,y=1040)
    for i in range(26):
        q=(t-13.55-i*.03)
        if q>0:
            r=random.Random(i); vx=r.uniform(-420,420); vy=-r.uniform(900,1500); note(c,640+vx*q,900+vy*q+1500*q*q,130,q*r.uniform(-6,6))
    register(c,640+sh,1046,1.75,fmt(n)+' €',cl((t-13.5)*5),t)
    pill(c,'Beispielrechnung',540,250)
def s6(c,t):
    u=t-14.8; cafe(c,t); window(c,90,520,280,360,t); lamp(c,860,380,t)
    # Maschine mit Spinnweben
    rr(c,620,700,360,400,24,'#C9D1DE',10); rr(c,650,735,300,90,12,INK,7); text(c,'AUS',800,806,72,RED); rr(c,680,880,240,46,10,INK,6); line(c,[(740,926),(740,960)],16,INK); line(c,[(860,926),(860,960)],16,INK); cup(c,800,1080,.75)
    for a in range(5): line(c,[(980,700),(980-160*math.cos(a*.39),700+160*math.sin(a*.39))],4,WHITE)
    for k in(60,105,150):
        c.new_path(); c.arc(980,700,k,math.pi/2,math.pi); c.set_line_width(4); col(c,WHITE); c.stroke()
    counter(c,y=1096)
    # Kalle liegt auf dem Tresen
    with at(c,330,1040,1.0,0):
        rr(c,-250,-20,60,74,20,PINK,8)
        c.save(); c.translate(230,-12); c.rotate(-math.pi/2+.08); figure(c,0,0,.92,t,face='sleep',lh=(-70,-380),rh=(50,-230),lf=(-6,0),rf=(26,4),blink=False); c.restore()
    for i in range(3):
        q=((t*.7+i/3)%1); text(c,'Z',110+q*120,840-q*230,60+q*60,WHITE,ol=8)
    k=pop(t,15.9)
    with at(c,540,330,k,-.03): rr(c,-370,-118,740,200,26,WHITE,11); text(c,'KAFFEES GEKOCHT: 0',0,24,104,INK,maxw=660)
def cal(c,x,y,s,m,big=None,colr=RED):
    with at(c,x,y,s):
        rr(c,-150,-170,300,340,20,WHITE,10); c.save(); rrp(c,-150,-170,300,340,20); c.clip(); rect(c,-150,-170,300,96,colr); c.restore(); rrp(c,-150,-170,300,340,20); stroke(c,10); line(c,[(-150,-74),(150,-74)],8,INK)
        for q in(-80,80): rr(c,q-11,-200,22,56,10,INK,0)
        text(c,m,0,-92,66,WHITE,maxw=250)
        if big: text(c,big,0,110,150,INK,maxw=260)
def s7(c,t):
    rect(c,-200,-200,W+400,G+200,'#24408A');
    for i in range(12): poly(c,[(540,900),(540+1500*math.cos(i*math.pi/6+t*.12),900+1500*math.sin(i*math.pi/6+t*.12)),(540+1500*math.cos(i*math.pi/6+.26+t*.12),900+1500*math.sin(i*math.pi/6+.26+t*.12))],'#2C4DA3',0)
    rect(c,-200,G,W+400,900,'#16295E'); rect(c,-200,G-5,W+400,10,INK)
    trick(c,1,t,18.35,('GELD SOFORT, ARBEIT SPÄTER',20.6))
    cal(c,245,760,.95*pop(t,19.6),'DEZEMBER'); cal(c,835,760,.95*pop(t,21.45),'SPÄTER',colr=GREY)
    if t>20.1:
        for i in range(5):
            q=cl((t-20.1-i*.1)/.4); note(c,245+(i-2)*14,lerp(300,845-i*22,q*q),190,(i-2)*.09)
    if t>22.2:
        with at(c,835,860,pop(t,22.25)): cup(c,-6,0,1.15,t)
    x=lerp(330,600,ease((t-21.1)/1.3)); mv=21.1<t<22.4
    k=walk(t-21.1) if mv else dict(lh=(-120,-330) if 20.2<t<21.1 else (-95,-190),rh=(120,-330) if 20.2<t<21.1 else (95,-190),bl=-1 if 20.2<t<21.1 else 1,br=1 if 20.2<t<21.1 else -1)
    figure(c,x,G+30,.82,t,face='grin' if t>20.2 else 'smile',look=(-.8,-.5) if t<21.4 else (.8,-.4),**k)
def table(c,x,y,items):
    rr(c,x-26,y,52,G-y+30,8,DWOOD,9); rr(c,x-90,G+16,180,24,10,DWOOD,8); rr(c,x-330,y-18,660,44,20,'#E8B27A',10)
    for n,dx in items:
        if n=='cup': cup(c,x+dx,y-22,.78,0)
        if n=='egg': rr(c,x+dx-70,y-34,140,16,8,WHITE,7); c.new_path(); c.arc(x+dx,y-38,46,math.pi,0); c.close_path(); fs(c,WHITE,7); circ(c,x+dx,y-58,17,GOLD,5)
        if n=='cake': poly(c,[(x+dx-64,y-24),(x+dx+64,y-24),(x+dx+64,y-84),(x+dx-64,y-118)],PINK,8); rect(c,x+dx-60,y-62,120,12,WHITE); circ(c,x+dx+40,y-112,15,RED,6)
        if n=='juice': rr(c,x+dx-28,y-124,56,102,8,'#FF9F2E',8); line(c,[(x+dx+6,y-110),(x+dx+30,y-172)],10,RED)
def s8(c,t):
    cafe(c,t); window(c,80,520,290,360,t,True); lamp(c,540,360,t); cal(c,880,690,.72,'JANUAR','12')
    it=[('egg',-190),('cup',-40),('cup',90),('egg',210)]
    guest(c,0,170,G+30,1.0,t,face='smile',look=(.8,.1),rh=(120,-250+math.sin(t*6)*18)); guest(c,1,910,G+30,1.0,t,face='grin',look=(-.8,.1),lh=(-120,-250+math.cos(t*6)*18),bl=1)
    figure(c,540,G-20,1.,t,face='grin',lh=(-110,-330),rh=(110,-330),bl=-1,br=1,bob=math.sin(t*4)*4)
    table(c,540,1050,it)
    k=pop(t,26.45)
    if k>0:
        with at(c,540,370,k,.03): bill(c,[('Frühstück für 2','58 €')],'58 €')
def bill(c,rows,total):
    rr(c,-260,-190,520,330,8,WHITE,10); text(c,'RECHNUNG',0,-112,64,INK)
    line(c,[(-220,-88),(220,-88)],5,GREY)
    for i,(a,b) in enumerate(rows): text(c,a,-220,-38+i*50,36,INK,'Poppins',True,'l'); text(c,b,220,-38+i*50,36,INK,'Poppins',True,'r')
    line(c,[(-220,-10),(220,-10)],5,GREY); text(c,total,0,108,110,RED)
def s9(c,t):
    rect(c,-200,-200,W+400,2300,'#F4B83A')
    for i in range(14): rect(c,-200,i*150-40+((t*40)%150),W+400,60,'#F7C456')
    pill(c,'Beispielrechnung',540,250)
    x0,w,y,h=120,840,620,200; f=ease((t-28.2)/.7); g=ease((t-29.75)/.55)
    text(c,'RECHNUNG 58 €',540,540,104,INK)
    rr(c,x0,y,w,h,26,WHITE,11)
    c.save(); rrp(c,x0,y,w,h,26); c.clip(); rect(c,x0,y,w*50/58*f,h,LIME); rect(c,x0+w*50/58,y,w*8/58*g,h,RED); c.restore(); rrp(c,x0,y,w,h,26); stroke(c,11); line(c,[(x0+w*50/58,y),(x0+w*50/58,y+h)],9,INK)
    if f>.5: text(c,'GUTSCHEIN 50 €',x0+w*25/58,y+128,82,WHITE,ol=7)
    k=pop(t,30.2)
    figure(c,330,1330,.98,t,face='wow' if t<30.2 else 'grin',look=(.5,-.7),lh=(-110,-200),rh=(140,-400) if t>28.3 else (95,-190),br=1)
    if t>30.3:
        for i in range(8): q=(t-30.3-i*.05);
        for i in range(8):
            q=t-30.3-i*.05
            if q>0: coin(c,845+random.Random(i).uniform(-260,160)*q,1010-900*q+1700*q*q,34,math.cos(q*14+i))
    if k>0:
        with at(c,845,1010,k,-.05): rr(c,-150,-105,300,190,26,RED,11); text(c,'+ 8 €',0,36,126,WHITE);
        line(c,[(900,832),(880,890)],12,INK)
def s10(c,t):
    cafe(c,t); lamp(c,120,560,t); lamp(c,960,560,t); trick(c,2,t,31.5,('MEHR ALS DER GUTSCHEIN',33.2))
    n=0
    it=[('cup',-210)]
    for k,(a,b) in {33.0:('cake',-70),33.45:('juice',60),33.9:('cake',190)}.items():
        if t>k: it.append((a,b)); n+=1
    guest(c,2,170,G+30,1.05,t,face='grin',look=(.8,.2),rh=(130,-260-40*abs(math.sin(t*5))),br=1)
    figure(c,900,G+30,1.05,t,face='evil',look=(-.8,.1),lh=(-80+math.sin(t*16)*12,-235),rh=(-50-math.sin(t*16)*12,-225),br=1,bl=1)
    table(c,540,1050,it)
    v=[50,54,58,63][n] if False else None
    if t>33:
        lab=['','+ KUCHEN','+ SAFT','+ NOCH EIN KUCHEN'][n]
        if lab:
            with at(c,535,800,pop(t,[0,33.0,33.45,33.9][n],.22),-.03): text(c,lab,0,0,100,GOLD,ol=12,maxw=450)
def dark(c,t):
    rect(c,-200,-200,W+400,2400,'#2B2350'); rect(c,-200,G,W+400,900,'#1D1738'); rect(c,-200,G-5,W+400,10,INK)
    for i in range(9): rect(c,i*140-40,-200,8,G+200,'#342B60')
    glow(c,540,700,700,'#8C7BFF',.25)
def s11(c,t):
    dark(c,t); window(c,690,360,270,330,t)
    op=ease((t-38.9)/.6); z=lerp(1,1.22,ease((t-38)/2.4)); c.save(); c.translate(540,1000); c.scale(z,z); c.translate(-540,-1000)
    if t<38.3:
        for i in range(3): guest(c,i+1,240+i*300,G+20,.9,t,face='smile',look=(0,.1),rh=(80,-300),br=1); voucher(c,240+i*300+74,G-260,150,-.1)
    else:
        rr(c,200,800,680,470,16,WOOD,11); rr(c,170,760,740,54,14,'#D89457',10)
        rr(c,240,1080,600,150,12,'#C98548',9); circ(c,540,1155,20,GOLD,7)
        d=op*95
        if op>0:
            rr(c,232,846-4,616,120,8,'#3A2413',8); voucher(c,540,880-out((t-39.3)/.4)*70+60*(1-op),330,-.07)
        rr(c,240-d*.15,850+d,600+d*.3,150,12,'#C98548',9); circ(c,540,925+d,20,GOLD,7)
        # Lampe
        glow(c,310,600,330,'#FFD98A',.6); rr(c,300,640,22,120,6,INK,0); poly(c,[(250,560),(372,560),(410,660),(212,660)],GOLD,9)
    c.restore()
def s12(c,t):
    rect(c,-200,-200,W+400,2400,'#8A5A30'); rr(c,40,300,1000,1010,30,'#3A2413',14); rr(c,80,340,920,930,18,'#5A3A20',0)
    for i in range(6): rect(c,80,400+i*160,920,5,'#4C3019')
    z=lerp(1.0,1.1,ease((t-40.5)/4)); c.save(); c.translate(540,800); c.scale(z,z); c.translate(-540,-800)
    voucher(c,400,560,560,-.12,dust=cl((t-40.8)/2))
    k=pop(t,41.05)
    for i in range(3):
        with at(c,[690,820,945][i],[1040,930,1060][i],k,[-.35,.12,.5][i]): rr(c,-34,-100,68,200,12,INK,8); rr(c,-34,-100,68,62,12,GOLD,8); rr(c,-14,-120,28,24,5,GREY,6); text(c,'+',0,-56,50,INK)
    k=pop(t,42.15)
    with at(c,360,1010,k,-.5+math.sin(t*3)*.04):
        circ(c,-110,0,66,GOLD,10); circ(c,-110,0,28,'#5A3A20',9); rr(c,-46,-17,220,34,8,GOLD,9); rr(c,112,10,24,52,5,GOLD,8); rr(c,150,10,24,40,5,GOLD,8)
    if t>42.8:
        for i,(x,y) in enumerate([(200,860),(560,1120),(600,820)]):
            with at(c,x,y,pop(t,42.85+i*.15),(i-1)*.2): text(c,'?',0,0,170,WHITE,ol=12)
    with at(c,880,480,.9,.3): line(c,[(-40,-60),(-40,50),(30,50),(30,-40),(-16,-40),(-16,26)],12,GREY)
    c.restore()
def s13(c,t):
    rect(c,-200,-200,W+400,G+200,'#1F5FA8')
    for i in range(10): rect(c,-200,i*130-60,W+400,60,'#2468B4')
    rect(c,-200,G,W+400,900,'#153F73'); rect(c,-200,G-5,W+400,10,INK)
    yr=2026+min(3,int(max(0,(t-46.2)/.42))); f=((t-46.2)/.42)%1 if 46.2<t<47.46 else 1
    cal(c,560,760,1.75,'DEZ' if t<46.2 else '31. DEZ',None)
    text(c,str(yr),560,930,230,INK if yr<2029 else RED)
    if f<1:
        c.save(); c.translate(560,632); c.scale(1.75,max(.02,math.cos(f*math.pi/2))); rr(c,-146,0,292,166,8,WHITE,7); c.restore()
    if t<46.3: voucher(c,610,1075,330,-.06)
    if yr==2029:
        with at(c,560,330,pop(t,47.9),-.03): text(c,'GÜLTIG BIS ENDE 2029',0,30,108,GOLD,ol=13,maxw=880)
    else: text(c,'GUTSCHEIN AUS 2026',560,370,96,WHITE,ol=11,maxw=860)
    figure(c,200,G+30,.95,t,face='smirk',look=(.7,-.5),lh=(-60,-195),rh=(135,-330),br=1)
def s14(c,t):
    cafe(c,t); shelf(c,560,600,420); lamp(c,200,420,t)
    guest(c,3,880,G+40,1.0,t,face='sad' if t>50.4 else 'smile',look=(-.8,0),lh=(-150,-270),bl=-1)
    sh=math.sin(t*9)*.07*(t>50.2)
    figure(c,330,1150,1.15,t,face='flat' if t<51 else 'smirk',look=(.8+sh*8,0),headtilt=sh,lh=(-100,-200),rh=(165,-320),br=1,legs=False)
    counter(c,y=1030,w=640,x=-80); voucher(c,690,960,300,.06,fill='#D9CFAE' if t>50.9 else GOLD)
    k=cl((t-50.9)/.14)
    if t>50.9:
        with at(c,600,800,lerp(2.2,1,k),-.14): c.push_group(); rr(c,-310,-92,620,170,18,WHITE,0); rrp(c,-310,-92,620,170,18); stroke(c,16,RED); text(c,'VERJÄHRT',0,56,150,RED); c.pop_group_to_source(); c.paint_with_alpha(k)
def s15(c,t):
    rect(c,-200,-200,W+400,2400,'#23483F')
    for i in range(9): rect(c,i*140-60,-200,60,2400,'#285046')
    pill(c,'Beispielrechnung',540,250)
    for i in range(20):
        x=180+(i%4)*240; y=520+(i//4)*128; k=pop(t,52.3+i*.06,.25)
        if k>0: voucher(c,x,y,212*k,random.Random(i).uniform(-.08,.08),dust=.8,fill='#E3C067')
    if t>54.9:
        a=cl((t-54.9)/.15); rect(c,-200,-200,W+400,2400,'#0D1F1A',.62*a)
        n=1000*ease((t-55.0)/.75)
        with at(c,540,640,pop(t,54.95)): text(c,'20 MAL 50 €',0,-110,120,WHITE,ol=10); text(c,fmt(n)+' €',0,130,260,GOLD,ol=18,maxw=900)
        figure(c,540,G+50,.86,t,face='grin',lh=(-150,-360),rh=(150,-360),bl=-1,br=1,bob=-abs(math.sin(t*7))*26)
        pill(c,'Beispielrechnung',540,250,WHITE,INK)
        if t>56.3:
            for i in range(14):
                r=random.Random(i+40); q=((t-56.3)*.7+r.random())%1; coin(c,r.uniform(60,1020),-60+q*1500,36,math.cos(t*8+i))
        pill(c,'Beispielrechnung',540,250,WHITE,INK)
def s16(c,t):
    cafe(c,t); window(c,70,540,270,340,t); shelf(c,620,640,400); lamp(c,540,330,t)
    figure(c,540,1150,1.2,t,face='smile',lh=(-110,-205),rh=(150,-300),br=1,legs=False,look=(.5,.1)); counter(c,y=1030); cup(c,540+150*1.2+10,1150-300*1.2+8,1.15,t)
def s17(c,t):
    cafe(c,t); lamp(c,160,420,t); lamp(c,920,420,t)
    q=out((t-61.65)/.4)
    for i in range(14):
        a=i*math.pi/7+t*.35
        if q>0: poly(c,[(540,800),(540+1500*q*math.cos(a),800+1500*q*math.sin(a)),(540+1500*q*math.cos(a+.2),800+1500*q*math.sin(a+.2))],GOLD,0,a=.28)
    rect(c,-200,G,W+400,900,FLOOR)
    figure(c,540,1120,1.2,t,face='evil' if t<62.6 else 'wink',lh=(-190,-330),rh=(190,-330),bl=-1,br=1,legs=False); counter(c,y=1030)
    k=pop(t,61.65)
    with at(c,540,950,k):
        rr(c,-380,-130,760,220,20,RED,12); rr(c,-380,-130,760,60,20,GOLD,9); text(c,'VERGESSLICHKEIT',0,50,112,WHITE,maxw=690); text(c,'FRISCH AUS DER SCHUBLADE',0,-82,40,INK)
def s18(c,t):
    dark(c,t); window(c,700,330,260,320,t); glow(c,540,900,620,'#FFD98A',.35)
    rr(c,110,960,860,330,16,WOOD,12); rr(c,80,1010-44,920,50,14,'#D89457',10)
    u=out((t-63.45)/.4); y=lerp(1330,1150,u)
    c.save(); c.rectangle(-200,-200,W+400,1010+200-40); c.clip()
    pt=t>64.6
    figure(c,540,y+60,1.3,t,face='wink' if 65.0<t<65.5 else 'grin',lh=(-160,-310+math.sin(t*4)*10),rh=(60 if pt else 130,-250 if pt else -300),bl=-1,br=-1 if pt else 1,legs=False)
    voucher(c,540-160*1.3,y+60-330*1.3+math.sin(t*4)*13,330,-.16)
    c.restore()
    rr(c,170,1040,740,200,14,'#C98548',10); circ(c,540,1140,24,GOLD,8)
    with at(c,540,300,pop(t,64.7),-.03): text(c,'WELCHER LIEGT',0,-10,136,WHITE,ol=14,maxw=860); text(c,'BEI DIR?',0,158,170,GOLD,ol=16,maxw=860)
SC=[(0,s1),(2.05,s1b),(4.85,s2),(6.56,s3),(10.5,s4),(12.55,s5),(14.8,s6),(17.95,s7),(23.22,s8),(28.08,s9),(31.46,s10),(35.78,s11),(40.56,s12),(44.5,s13),(49.48,s14),(52.18,s15),(58.6,s16),(61.08,s17),(63.45,s18)]
DUR=68.0
