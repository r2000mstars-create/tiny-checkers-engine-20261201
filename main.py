import json,os,sys,urllib.request
U=os.environ["MAKEFUN_ENV_URL"]
NB=[[] for _ in range(32)];JP=[[] for _ in range(32)]
for i in range(32):
 r=i//4;f=(i%4)*2+(r&1)
 for dr in(-1,1):
  for df in(-1,1):
   r2,f2=r+dr,f+df
   if 0<=r2<8 and 0<=f2<8:
    j=r2*4+(f2-(r2&1))//2;NB[i].append((dr,j))
    r3,f3=r+2*dr,f+2*df
    if 0<=r3<8 and 0<=f3<8:JP[i].append((dr,j,r3*4+(f3-(r3&1))//2))
NM={0:"a1",1:"c1",2:"e1",3:"g1",4:"b2",5:"d2",6:"f2",7:"h2",8:"a3",9:"c3",10:"e3",11:"g3",12:"b4",13:"d4",14:"f4",15:"h4",16:"a5",17:"c5",18:"e5",19:"g5",20:"b6",21:"d6",22:"f6",23:"h6",24:"a7",25:"c7",26:"e7",27:"g7",28:"b8",29:"d8",30:"f8",31:"h8"}
def caps(b,p,side):
 pc=b[p];king=pc.isupper();out=[]
 def rec(bb,pos,path,n,gain):
  ext=False
  for dr,mid,land in JP[pos]:
   if not king and dr!=(1 if side==0 else -1):continue
   m=bb[mid]
   if m=="." or (m.lower()=="b")==(side==0) or bb[land]!="." :continue
   nb=bb[:];nb[pos]=".";nb[mid]="."
   crowned=(not king) and (land//4==(7 if side==0 else 0))
   nb[land]=pc.upper() if crowned else pc
   g2=gain+(280 if m.isupper() else 100)
   if crowned:out.append((path+[land],nb,g2))
   else:rec(nb,land,path+[land],n+1,g2)
   ext=True
  if not ext and n:out.append((path,bb,gain))
 rec(b,p,[p],0,0)
 return out
def gen(b,side):
 mv=[]
 for p in range(32):
  if b[p]!="." and (b[p].lower()=="b")==(side==0):mv+=caps(b,p,side)
 if mv:return [("".join(NM[x] for x in pa),nb,1,g) for pa,nb,g in mv]
 out=[]
 for p in range(32):
  pc=b[p]
  if pc=="." or (pc.lower()=="b")!=(side==0):continue
  king=pc.isupper()
  for dr,j in NB[p]:
   if not king and dr!=(1 if side==0 else -1):continue
   if b[j]!=".":continue
   cr=(not king) and j//4==(7 if side==0 else 0)
   nb=b[:];nb[p]=".";nb[j]=pc.upper() if cr else pc
   out.append((NM[p]+NM[j],nb,0,150 if cr else 0))
 return out
PS=[]
for i in range(32):
 r=i//4;f=(i%4)*2+(r&1)
 PS.append(7*r+(6 if f in(3,4) and 2<=r<=5 else 0)-(4 if f in(0,7) else 0)+(10 if r==0 else 0))
def ev(b,side):
 s=0;t=0
 for i,c in enumerate(b):
  if c==".":continue
  t+=1
  if c=="b":s+=100+PS[i]
  elif c=="B":s+=300
  elif c=="w":s-=100+PS[31-i]
  else:s-=300
 s+=s*(24-t)//56
 return s if side==0 else -s
TT={};ND=[0];BUD=8000
def ab(b,side,d,al,be):
 ND[0]+=1
 if ND[0]>BUD:return ev(b,side)
 ms=gen(b,side)
 if not ms:return -100000-d*10
 if d<=0:
  if ms[0][2]:
   best=-10**9
   for _,nb,_,_ in sorted(ms,key=lambda m:-m[3]):
    v=-ab(nb,1-side,0,-be,-al);best=max(best,v);al=max(al,v)
    if al>=be:break
   return best
  return ev(b,side)
 key=("".join(b),side)
 hit=TT.get(key)
 if hit and hit[0]>=d:return hit[1]
 ms=sorted(ms,key=lambda m:-m[3])
 if hit and hit[2]:
  ms=sorted(ms,key=lambda m:m[0]!=hit[2])
 best=-10**9;bm=None
 for name,nb,_,_ in ms:
  v=-ab(nb,1-side,d-1,-be,-al)
  if v>best:best=v;bm=name
  al=max(al,v)
  if al>=be:break
 if ND[0]<=BUD:TT[key]=(d,best,bm)
 return best
def choose(pos,legal):
 parts=pos.split();b=list(parts[0]);side=0 if parts[1]=="b" else 1
 mine=gen(b,side)
 if {m[0] for m in mine}!=set(legal):return legal[0]
 if len(mine)==1:return mine[0][0]
 if len(TT)>300000:TT.clear()
 t=sum(1 for c in b if c!=".")
 globals()["BUD"]=4000 if t>16 else 6000 if t>10 else 11000
 best=mine[0][0]
 for d in range(4,24):
  ND[0]=0;bv=-10**18;bm=None
  for name,nb,c,g in sorted(mine,key=lambda m:-m[3]):
   v=-ab(nb,1-side,d-1,-10**18,10**18)
   if v>bv:bv=v;bm=name
  if ND[0]>BUD:break
  best=bm;mine=sorted(mine,key=lambda m:m[0]!=best)
 return best
def post(p,body):
 q=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with urllib.request.urlopen(q) as r:return json.load(r)
while 1:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
