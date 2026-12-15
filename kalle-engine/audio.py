import numpy as np,wave,subprocess
from scipy.signal import butter,sosfilt
SR=44100; D=68.0; N=int(SR*D); rng=np.random.default_rng(4)
subprocess.run('ffmpeg -v error -y -i voice.mp3 -af highpass=f=70,loudnorm=I=-16:TP=-2 -ac 1 -ar 44100 -f s16le v.raw',shell=True,check=True)
v=np.fromfile('v.raw',np.int16).astype(float)/32768; V=np.zeros(N); V[:min(N,len(v))]=v[:N]
fx=np.zeros(N); mu=np.zeros(N)
def add(b,x,t,g=1.):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: b[i:i+n]+=x[:n]*g
T=lambda d: np.arange(int(d*SR))/SR
def whoosh(d=.28):
    t=T(d); n=rng.standard_normal(len(t)); n=sosfilt(butter(2,[500,3800],'band',fs=SR,output='sos'),n); return n*np.sin(np.pi*t/d)**2*.5
def popp(f=420): t=T(.11); return np.sin(2*np.pi*(f*t+900*t*t))*np.exp(-t*34)
def coin(f=1960): t=T(.5); return sum(a*np.sin(2*np.pi*f*k*t) for k,a in((1,1),(1.5,.6),(2.76,.35)))*np.exp(-t*9)*.4
def ching():
    x=np.zeros(int(.9*SR)); 
    for dt,f in((0,1568),(.07,2093),(.14,2637)): c=coin(f); i=int(dt*SR); x[i:i+len(c)]+=c
    n=rng.standard_normal(2200)*np.exp(-np.arange(2200)/500)*.4; x[:2200]+=n; return x
def thud(): t=T(.25); return np.sin(2*np.pi*(150*t-190*t*t))*np.exp(-t*16)+rng.standard_normal(len(t))*np.exp(-t*70)*.4
def tick(): t=T(.04); return rng.standard_normal(len(t))*np.exp(-t*150)
def pluck(f,d=.5): t=T(d); return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)+.2*np.sin(6*np.pi*f*t))*np.exp(-t*8)*np.minimum(1,t*300)
import scenes as S
for a,_ in S.SC[1:]: add(fx,whoosh(),a-.14,.35)
for t,g in((.02,.35),(2.45,.22),(13.6,.5),(20.45,.4),(30.35,.4),(55.0,.55)): add(fx,ching(),t,g)
for t in(2.55,8.62,15.9,19.6,21.45,22.25,26.45,33.0,33.45,33.9,41.05,42.15,42.85,43.0,43.15,64.7): add(fx,popp(380+(t*37)%160),t,.4)
for t in(7.48,7.5+.35,7.5+.7,7.3+1.05,18.35,31.5,50.95,61.68): add(fx,thud(),t,.6)
for i in range(9): add(fx,coin(1800+i*40),2.1+i*.24+.4,.1)
for i in range(22): add(fx,tick(),10.6+i*.065,.25)
for i in range(16): add(fx,tick(),12.75+i*.06,.22)
for i in range(3): add(fx,whoosh(.16),46.2+i*.42,.4)
for i in range(20): add(fx,popp(500+i*14),52.3+i*.06,.1)
add(fx,whoosh(.6),38.9,.45)
# Musik: verspieltes Pizzicato, 112 BPM
bt=60/112; ch=[(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)]; f=lambda m:440*2**((m-69)/12)
k=0;t=0.
while t<D:
    c=ch[(k//8)%4]; s=k%8
    dk=.55 if 35.8<t<44.5 else 1.
    if s in(0,3,4): add(mu,pluck(f(c[0]),.6),t,.55)
    if s in(2,6): 
        for m in c[1:]: add(mu,pluck(f(m+12),.28),t,.14*dk)
    if s in(1,5,7) and dk==1: add(mu,pluck(f(c[1+(k*5)%3]+12),.3),t,.17)
    if s%2==0: add(mu,tick(),t+bt/2*0,.05*dk)
    k+=1;t+=bt/2
env=np.convolve(np.abs(V),np.ones(4410)/4410,'same'); duck=1-.45*np.clip(env/.06,0,1)
mx=V+fx*.30+mu*.17*duck; f0=int(.35*SR); mx[-f0:]*=np.linspace(1,0,f0)
mx=np.tanh(mx*1.05); mx/=max(1,np.abs(mx).max()/.97)
w=wave.open('mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mx*32767).astype(np.int16).tobytes()); w.close()
