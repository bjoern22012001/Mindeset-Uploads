from render import *
import scenes as S, numpy as np, cv2
s,c=surf(); t=.8
S.cafe(c,t); S.window(c,70,640,230,300,t); 
for i in range(14):
    a=i*math.pi/7; poly(c,[(540,900),(540+1500*math.cos(a),900+1500*math.sin(a)),(540+1500*math.cos(a+.2),900+1500*math.sin(a+.2))],GOLD,0,a=.22)
rect(c,-200,S.G,W+400,900,FLOOR); rect(c,-200,S.G-5,W+400,10,INK)
for i,(x,y,r) in enumerate([(110,820,-.4),(960,760,.5),(930,1080,-.3),(130,1120,.4),(250,1240,-.2),(860,1290,.25)]): note(c,x,y,190,r)
figure(c,540,1350,1.15,t,face='evil',lh=(-150,-290),rh=(150,-290),lf=(-60,0),rf=(60,0),bl=-1,br=1)
voucher(c,540,1110,560,-.03)
with at(c,540,350,1,-.035): text(c,'10.000 €',0,0,230,GOLD,ol=20,maxw=880); text(c,'OHNE 1 KAFFEE?',0,150,130,WHITE,ol=15,maxw=860)
s.flush(); cv2.imwrite('Titelbild-Gutscheine.jpg',np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)[:,:,:3],[1,93])
