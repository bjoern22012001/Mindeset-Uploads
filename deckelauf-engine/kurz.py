from eng import *
def P(txt,y,col=OR,size=64,icon=None): return lambda o,t,D,mp: blend(o,pill(txt,size,col,icon=icon),540,y,ease(t/.3)*ease((D-t)/.2))
def linie(ay,lab,col,dy=-70):
    def f(o,t,D,mp):
        e=ease(t/.4); _,y=mp(.5,ay); cv2.line(o,(0,int(y)),(int(1080*e),int(y)),(col[2],col[1],col[0]),8,cv2.LINE_AA); blend(o,pill(lab,62,col),540,y+dy,e)
    return f
def gross(txt,y,col=OR,size=150): return lambda o,t,D,mp: blend(o,text(txt,size,col,"Bold",12),540,y,ease(t/.2)*ease((D-t)/.2))
def waerme(o,t,D,mp):
    k=smooth((t-2.0)/2.2); blend(o,text(f"+{20*k:.0f} °C",110,RD if k>.5 else WH,"Bold",10),540,560,ease(t/.3)); blend(o,text(f"{50+k:.1f} Liter".replace(".",","),120,OR if k>.98 else WH,"Bold",10),540,1120,ease(t/.3))
SH={
"a":dict(titel="Woher weiß die Zapfpistole,\nwann der Tank voll ist?",tgr=66,schluss="Ganze Folge auf dem Kanal",
 spans=[("01",0.,1.75),("01",22.3,27.6),("03",7.5,15.5),("04",11.6,16.9),("04",21.1,25.5),("04",34.85,38.7),("04",42.5,59.3)],
 crop=[("04",34.8,46.2,.56,926),("04",51.6,55.,.55,926),("04",56.3,59.4,.5,1500),("03",7.5,11.05,.42,1200)],
 extra=[("04",53.2,54.3,gross("KLACK",1130,size=200)),("04",56.6,59.3,P("Kein Strom",520,RD,60,"no")),("04",57.4,59.3,P("Keine Software",650,RD,60,"no")),("04",48.05,49.1,P("1  Loch zu",1180)),("04",49.2,50.25,P("2  keine Luft",1180)),("04",50.35,51.7,P("3  Membran hoch",1180)),("04",51.85,53.05,P("4  Stift raus",1180))]),
"b":dict(titel="In deinen 50-Liter-Tank\npassen rund 60",tgr=74,schluss="Wohin? Ganze Folge ansehen",
 spans=[("06",2.05,10.75),("06",11.05,17.75),("06",18.3,50.8)],
 crop=[("06",0.,10.05,.5,1200),("06",18.3,30.6,.5,1200),("06",30.65,34.6,.545,1540),("06",46.7,50.9,.62,926)],
 extra=[("06",4.2,10.0,linie(.492,"50 Liter",WH,80)),("06",7.0,10.0,linie(.352,"rund 60 Liter",OR)),("06",21.2,23.7,gross("15–20 %",1130)),("06",34.8,43.7,waerme)],
 ohne=[("06",18.3,27.7)]),
}
