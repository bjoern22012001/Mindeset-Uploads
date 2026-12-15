from render import *
import numpy as np,cv2
s=cairo.ImageSurface(cairo.FORMAT_RGB24,1080,1080); c=cairo.Context(s)
rect(c,0,0,1080,1080,GOLD)
for i in range(14):
    a=i*math.pi/7+.1; poly(c,[(540,600),(540+1200*math.cos(a),600+1200*math.sin(a)),(540+1200*math.cos(a+.22),600+1200*math.sin(a+.22))],'#FFDB73',0)
figure(c,525,1660,2.25,.6,face='evil',lh=(-110,-150),rh=(110,-150),legs=False,blink=False)
s.flush(); im=np.frombuffer(s.get_data(),np.uint8).reshape(1080,1080,4)[:,:,:3]; cv2.imwrite('Profilbild-Kalle.png',im)
m=np.full((1080,1080,3),40,np.uint8); k=np.zeros((1080,1080),np.uint8); cv2.circle(k,(540,540),540,255,-1); m[k>0]=im[k>0]
t=np.full((480,900,3),40,np.uint8); t[0:480,0:480]=cv2.resize(m,(480,480),interpolation=cv2.INTER_AREA); t[160:290,560:690]=cv2.resize(m,(130,130),interpolation=cv2.INTER_AREA); t[200:248,760:808]=cv2.resize(m,(48,48),interpolation=cv2.INTER_AREA); cv2.imwrite('profil_test.jpg',t)
