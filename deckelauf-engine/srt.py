import json,re,difflib,edit as E
from txt import T
n=lambda s:re.sub(r"[^a-zäöüß0-9]","",s.lower()); out=[]
for c in T:
    A=T[c].split(); W=E.WD[c]; sm=difflib.SequenceMatcher(None,[n(a) for a in A],[n(w[2]) for w in W],autojunk=False); ts=[None]*len(A)
    for i,j,k in sm.get_matching_blocks():
        for q in range(k): ts[i+q]=(W[j+q][0],W[j+q][1])
    i=0
    while i<len(A):
        if ts[i] is None:
            j=i
            while j<len(A) and ts[j] is None: j+=1
            a=ts[i-1][1] if i else 0.; b=ts[j][0] if j<len(A) else E.DUR[c]
            for q in range(i,j): ts[q]=(a+(b-a)*(q-i)/(j-i),a+(b-a)*(q-i+1)/(j-i))
            i=j
        else: i+=1
    cur=[];s=None
    def flush():
        global cur
        if cur: out.append([E.G(c,ts[cur[0]][0]),E.G(c,ts[cur[-1]][1]-.0)+.12," ".join(A[q] for q in cur)]); cur=[]
    for q,w in enumerate(A):
        if cur and len(" ".join(A[x] for x in cur))+len(w)>72: flush()
        cur.append(q)
        if w[-1] in ".?!": 
            if len(" ".join(A[x] for x in cur))>22 or (q+1<len(A) and ts[q+1][0]-ts[q][1]>.45) or q+1==len(A): flush()
        elif w[-1] in ",:" and len(" ".join(A[x] for x in cur))>48: flush()
def f(t): ms=int(t*1000); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
L=[]
for i,(a,b,x) in enumerate(out):
    if i+1<len(out): b=min(max(b,a+.9),out[i+1][0]-.04)
    if len(x)>40:
        m=min((k for k in range(len(x)) if x[k]==" "),key=lambda k:abs(k-len(x)/2)); x=x[:m]+"\n"+x[m+1:]
    L.append(f"{i+1}\n{f(a)} --> {f(b)}\n{x}\n")
open("Deckel_auf_Folge_1_Untertitel.srt","w").write("\n".join(L)); print(len(L)); print("\n".join(L[:5])); print("min Dauer",min(b-a for a,b,_ in out))
