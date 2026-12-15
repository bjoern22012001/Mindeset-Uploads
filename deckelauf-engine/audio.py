import numpy as np, subprocess, wave, inspect
import edit as E
SR=48000; N=int(E.END*SR); t=np.arange(N,dtype=np.float32)/SR; rng=np.random.default_rng(2)
def rd(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-f","f32le","-ac","1","-ar","48000","-"],capture_output=True).stdout,np.float32).astype(np.float64)
vo=np.zeros(N,np.float32)
for c in E.OFF:
    v=rd(f"v/{c}.mp3"); r=np.sqrt(np.mean(v[np.abs(v)>.01]**2)); v=v*(.11/r); cuts=[0]+[x for x,_ in E.PAUSE.get(c,[])]+[len(v)/SR]
    for a,b in zip(cuts,cuts[1:]):
        s=v[int(a*SR):int(b*SR)].copy(); f=int(.008*SR); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); i=int(E.G(c,a)*SR); s=s[:N-i]; vo[i:i+len(s)]+=s
def band(x,lo,hi): F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); F*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4); return np.fft.irfft(F,len(x))
fx=np.zeros(N,np.float32); loud=np.ones(N,np.float32)
def add(s,at,g):
    a=int(at*SR); 
    if a<0 or a>=N: return
    s=s[:N-a]; fx[a:a+len(s)]+=s*g
def clack():
    n=int(.35*SR); x=np.arange(n)/SR; s=rng.standard_normal(n)*np.exp(-x*420)*.9
    for f,d,g in((2350,60,.5),(3720,85,.35),(940,38,.6),(310,26,.7),(5100,120,.2)): s+=g*np.sin(2*np.pi*f*x)*np.exp(-x*d)
    k=int(.028*SR); s2=np.zeros(n); s2[k:]=s[:-k]*.45; s=s+s2; return s/np.abs(s).max()
def whoosh(d,lo,hi): n=int(d*SR); x=np.linspace(0,1,n); s=band(rng.standard_normal(n),lo,hi); s/=np.abs(s).max(); return s*np.sin(np.pi*x)**2
def ding(f=880): n=int(1.2*SR); x=np.arange(n)/SR; return (np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*f*2.01*x))*np.exp(-x*5)*.5
def tick(): n=int(.03*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*1900*x)*np.exp(-x*220)
for a in (.12,E.KL4,E.KL5,E.KL8,E.KLE): add(clack(),a,.5); loud[int(max(0,a-.02)*SR):int((a+.4)*SR)]=1.8
a=E.G("01",28.0); add(whoosh(1.5,200,1800),a-.05,.22); add(clack(),a+.05,.14)
fl=band(rng.standard_normal(20*SR),250,1500); fl/=np.abs(fl).max(); flow=np.tile(fl.astype(np.float32),N//len(fl)+1)[:N]; env=np.zeros(N,np.float32)
ends=[c[0] for c in E.CL[1:]]
for (a,f),b in zip(E.CL,ends):
    if f is None: continue
    nm=None
    if f.__closure__:
        d=dict(zip(f.__code__.co_freevars,[c.cell_contents for c in f.__closure__])); nm=d.get("name"); sp=d.get("sp",1)
        if nm in("n2","n4","n5","n6","n9") and sp: env[int(a*SR):int(b*SR)]=1
        if nm=="n8b" and d.get("off",0)>4: env[int(a*SR):int((b if 0 else a+.8)*SR)]=.8
    if nm is None: add(whoosh(.55,300,1600),a-.22,.07)
    if f is E.price: [add(tick(),a+.55+.14*i,.10) for i in range(1,14)]; add(ding(1174),a+.55+.14*13,.06)
env=np.interp(t,t[::480],np.convolve(env[::480],np.ones(15)/15,"same")).astype(np.float32); fx+=flow*(1+.25*np.sin(2*np.pi*3.1*t)+.15*np.sin(2*np.pi*7.3*t))*env*.055
for x,b in((48.1,0),(49.2,0),(50.35,0),(51.85,0)): add(ding(587),E.G("04",x),.07)
a=E.G("04",50.35); n=int(4.2*SR); x=np.arange(n)/SR; f0=90+70*(x/4.2)**2; s=np.sin(2*np.pi*np.cumsum(f0)/SR)*(x/4.2)**1.5; s[-900:]*=np.linspace(1,0,900); add(s,E.KL4-4.2,.09)
a=E.CL[[i for i,c in enumerate(E.CL) if c[1] and c[1].__closure__ and "r1" in [q.cell_contents for q in c[1].__closure__ if isinstance(q.cell_contents,str)]][0]][0]; add(ding(880),a+.78,.10)
# ruhiges Musikbett: Akkordflaechen und Tupfer
mu=np.zeros(N,np.float32); ch=[(146.8,220.,293.7,349.2),(116.5,174.6,233.1,349.2),(130.8,196.,261.6,329.6),(110.,164.8,220.,329.6)]; bar=6.; i=0
while i*bar<E.END:
    c=ch[i%4]; n=int((bar+2.2)*SR); x=np.arange(n)/SR; ev=np.clip(x/1.6,0,1)*np.clip((bar+2.2-x)/2.2,0,1); s=np.zeros(n)
    for f in c:
        for dt,g in((.997,.5),(1.003,.5)): s+=g*(np.sin(2*np.pi*f*dt*x)+.22*np.sin(4*np.pi*f*dt*x+.5))
    a=int(i*bar*SR); s=(s*ev)[:N-a]; mu[a:a+len(s)]+=s*.22
    for j in range(8):
        f=c[[0,2,3,1,2,3,1,2][j]]*2; m=int(1.1*SR); y=np.arange(m)/SR; p=np.sin(2*np.pi*f*y)*np.exp(-y*6)*(1-np.exp(-y*300)); b=int((i*bar+j*.75)*SR); p=p[:max(0,N-b)]; mu[b:b+len(p)]+=p*.16
    i+=1
mu/=np.abs(mu).max(); e=np.abs(vo); ed=e[:N//480*480].reshape(-1,480).mean(1); e=np.interp(t,np.arange(len(ed))*.01+.005,np.convolve(ed,np.ones(25)/25,'same')).astype(np.float32); duck=1-.5*np.clip(e/.04,0,1)
mg=np.interp(t,[0,1.5,E.SPEND,E.SPEND+1.5,E.END-2.5,E.END],[0,1,1,1.9,1.6,0]); quiet=np.ones(N,np.float32); quiet[int(E.G("04",46.3)*SR):int((E.KL4+.6)*SR)]=.15; quiet=np.convolve(quiet[::100],np.ones(240)/240,"same").repeat(100)[:N]
duckfx=np.where(loud>1,1,1-.45*np.clip(e/.04,0,1)); mix=.5*(vo*2.2+fx*duckfx*1.15+mu*mg*duck*quiet*.115); mix=np.tanh(mix*1.02)
st=(np.stack([mix,mix],1)*31000).astype(np.int16); w=wave.open("mix.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
for nme,z in(("vo",vo*2.2),("fx",fx*duckfx),("mu",mu*mg*duck*quiet*.085)): print(nme,"rms dB",round(20*np.log10(np.sqrt(np.mean(z**2))+1e-9),1),"peak",round(np.abs(z).max(),2))
np.savez('stems.npz',vf=(.5*(vo*2.2+fx*duckfx*1.15)).astype(np.float16),mu=(.5*mu*.115).astype(np.float16))  # fuer shorts.py
