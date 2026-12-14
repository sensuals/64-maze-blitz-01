import os,gc;gc.disable();_T=b'1'*35+b'0'+b'1'*220;_C=bytes(35)+b'\x01'+bytes(220);_S={};_E=set()
def _tr(n):
 f=_S.get(n)
 if f is None:
  t='_cell'if n in('_un','_pp')else n
  if t not in _E:exec(_SRC[t],globals());_E.add(t)
  f=globals()[n];_S[n]=f
 return f
def _sm(R,C,rows):
 jn=b''.join(rows);si=jn.find(b'S');ei=jn.find(b'E')
 if R*C<=48:
  W2,g,sx,ex=_tr('_pp')(R,C,jn,si,ei);return _tr('_bi')(W2,g,sx,ex)
 sr,sc=divmod(si,C);er,ec=divmod(ei,C)
 if R>=20 and C>=20 and R*C>=2500 and rows[2][0::2].count(35)*2>=C and rows[1][1::2].count(35)==0:
  a=_tr('_lt')(R,C,jn.translate(_T),sr,sc,er,ec)
  if a is not None:return a
 return _tr('_rt')(R,C,rows,jn,si,ei,sr,sc,er,ec)
def solve(data):
 tk=data.split();t=int(tk[0]);ix=1;out=[];ap=out.append
 for _ in range(t):
  R=int(tk[ix]);C=int(tk[ix+1]);ix+=2;rows=tk[ix:ix+R];ix+=R;ap(str(_sm(R,C,rows)))
 return('\n'.join(out)+'\n').encode()
_SRC={'_rt':'''
def _rt(R,C,rows,jn,si,ei,sr,sc,er,ec):
 for r,c in ((sr,sc),(er,ec)):
  if (c==0 or jn[r*C+c-1]==35) and (c+1>=C or jn[r*C+c+1]==35) and (r==0 or jn[(r-1)*C+c]==35) and (r+1>=R or jn[(r+1)*C+c]==35):return -1
 W=C+1 if C&1==0 else C+2;sp=sr*W+C-1-sc;ep=er*W+C-1-ec;mh=abs(sr-er)+abs(sc-ec)
 def bi():
  W2,g,sx,ex=_tr('_pp')(R,C,jn,si,ei);return _tr('_bi')(W2,g,sx,ex)
 def un():
  W2,g,sx,ex=_tr('_pp')(R,C,jn,si,ei);return _tr('_un')(W2,g,sx,ex)
 if R*W<=2048:
  os_=(b'#'*(W-C)).join(rows[::-1]).translate(_T);o=int(os_,2)
  p=(o<<1)&o;q=(o>>1)&o;rr=(o<<W)&o;ss=(o>>W)&o
  jc=(((p&q)&(rr|ss))|((rr&ss)&(p|q))).bit_count();oc=o.bit_count()
  if jc*50>=oc*3:
   a=_tr('_fb')(W,o,1<<sp,1<<ep,mh)
   return a if a is not None else un()
  uok=oc<=900 or (oc-(((p&q)&~(rr|ss))|((rr&ss)&~(p|q))).bit_count())*8>=oc
 else:
  r=_tr('_rs')(R,C,rows,jn,si,ei,W,sp,ep)
  if type(r) is int:return r
  uok=r[0]
 fr=[ei];seen={ei};N=R*C
 for d in range(1,7):
  nw=[]
  for u in fr:
   for v in (u-1,u+1,u-C,u+C):
    if 0<=v<N and jn[v]!=35 and v not in seen and not (v==u-1 and u%C==0) and not (v==u+1 and u%C==C-1):
     if v==si:return d
     seen.add(v);nw.append(v)
  if not nw:return -1
  fr=nw
  if len(seen)>400:break
 if uok:return un()
 a=_tr('_cr')(R,C,jn.translate(_T),si,ei,er,ec)
 return a if a is not None else bi()
''','_pk':'''
def _pk(W,o,sp,ep,jc,oc,os_):
 a=(W-1)//2;b=(W+1)//2;st=(len(os_)-1)&1;Bo=int(os_[st::2],2);Wo=int(os_[1-st::2],2)
 se=sp&1==0;ee=ep&1==0
 sB=1<<(sp>>1) if se else 0;sW=0 if se else 1<<(sp>>1)
 eB=1<<(ep>>1) if ee else 0;eW=0 if ee else 1<<(ep>>1)
 Ba=Bo^eB;Wa=Wo^eW;fB=eB;fW=eW;k=0;nr=0
 for lv in range(1,21):
  if fB:
   fW=(fB|(fB>>1)|(fB<<a)|(fB>>b))&Wa;Wa^=fW;fB=0
   if not fW:return -1
   if fW&sW:return lv
   if lv%4==0 and lv>8 and fW.bit_count()<=1:nr+=1
  else:
   fB=(fW|(fW<<1)|(fW<<b)|(fW>>a))&Ba;Ba^=fB;fW=0
   if not fB:return -1
   if fB&sB:return lv
   if lv%4==0 and lv>8 and fB.bit_count()<=1:nr+=1
  k=lv
 if nr==3 and jc*5>=oc:return None
 Bv=Bo^Ba;Wv=Wo^Wa;Ba=Bo^sB;Wa=Wo^sW;fB=sB;fW=sW;d=0
 while True:
  if fB:
   fW=(fB|(fB>>1)|(fB<<a)|(fB>>b))&Wa;Wa^=fW;d+=1
   if not fW:return -1
   fB=(fW|(fW<<1)|(fW<<b)|(fW>>a))&Ba;d+=1
   if fB&Bv:
    if fW&Wv:return d-1+k
    return d+k
   Ba^=fB;fW=0
   if not fB:return -1
   if d>600 and fB.bit_count()<=16:return None
  else:
   fB=(fW|(fW<<1)|(fW<<b)|(fW>>a))&Ba;Ba^=fB;d+=1
   if not fB:return -1
   fW=(fB|(fB>>1)|(fB<<a)|(fB>>b))&Wa;d+=1
   if fW&Wv:
    if fB&Bv:return d-1+k
    return d+k
   Wa^=fW;fB=0
   if not fW:return -1
   if d>600 and fW.bit_count()<=16:return None
''','_lt':'''
def _lt(R,C,bt,sr,sc,er,ec):
 if b''.join([bt[r*C+1:(r+1)*C:2] for r in range(1,R,2)]).count(48):return None
 if b''.join([bt[r*C:(r+1)*C:2] for r in range(0,R,2)]).count(49):return None
 nr=R//2;nc=C//2;S=nc+1+(nc&1);a=(S-1)//2;b=(S+1)//2;pd=b"0"*(S-nc)
 Rs=pd.join([bt[(2*i+1)*C+2:(2*i+1)*C+2*nc-1:2]+b"0" for i in range(nr-1,-1,-1)])
 Ds=pd.join([bt[(2*i+2)*C+1:(2*i+2)*C+2*nc:2] if i<nr-1 else b"0"*nc for i in range(nr-1,-1,-1)])
 st=(len(Rs)-1)&1;RmB=int(Rs[st::2],2);RmW=int(Rs[1-st::2],2)
 st=(len(Ds)-1)&1;DmB=int(Ds[st::2],2);DmW=int(Ds[1-st::2],2)
 vs=(pd+b"1"*nc)*nr;st=(len(vs)-1)&1;Bvd=int(vs[st::2],2);Wvd=int(vs[1-st::2],2)
 so=0 if sr&1 and sc&1 else 1;eo=0 if er&1 and ec&1 else 1
 eB=eW=0;fB=fW=0;en=();sn=()
 for (r,c,tg) in ((er,ec,1),(sr,sc,0)):
  if r&1:
   i=r//2
   if c&1:u=(i*S+nc-1-c//2,)
   else:
    j=c//2;u=((i*S+nc-j,) if j>0 else ())+((i*S+nc-1-j,) if j<nc else ())
  else:
   j=c//2;i=r//2;u=(((i-1)*S+nc-1-j,) if i>0 else ())+((i*S+nc-1-j,) if i<nr else ())
  if tg:en=u
  else:sn=u
  for x in u:
   if tg:
    if x&1:eW|=1<<(x>>1)
    else:eB|=1<<(x>>1)
   elif x&1:fW|=1<<(x>>1)
   else:fB|=1<<(x>>1)
 if (fB&eB) or (fW&eW):return so+eo
 mh=(abs(sr-er)+abs(sc-ec))//2-1
 Ba=Bvd^fB;Wa=Wvd^fW;d=so;n=0
 if len(sn)>1:
  while fB or fW:
   nW=(((fB&RmB)>>1)|(fB&RmW)|((fB&DmB)<<a)|((fB>>b)&DmW))&Wa
   nB=(((fW<<1)&RmB)|(fW&RmW)|((fW&DmW)<<b)|((fW>>a)&DmB))&Ba
   d+=2;n+=1
   if n>=mh and ((nW&eW) or (nB&eB)):return d+eo
   Wa^=nW;Ba^=nB;fB=nB;fW=nW
  return -1
 if fW:
  fB=(((fW<<1)&RmB)|(fW&RmW)|((fW&DmW)<<b)|((fW>>a)&DmB))&Ba;d+=2;n+=1
  if n>=mh and fB&eB:return d+eo
  Ba^=fB
 while fB:
  fW=(((fB&RmB)>>1)|(fB&RmW)|((fB&DmB)<<a)|((fB>>b)&DmW))&Wa;d+=2;n+=1
  if n>=mh and fW&eW:return d+eo
  Wa^=fW
  fB=(((fW<<1)&RmB)|(fW&RmW)|((fW&DmW)<<b)|((fW>>a)&DmB))&Ba;d+=2;n+=1
  if n>=mh and fB&eB:return d+eo
  Ba^=fB
 return -1
''','_cell':'''
def _pp(R,C,jn,si,ei):
 W=C+2;cl=jn.translate(_C);bd=b""*W
 pd=bd+b"".join([b""+cl[r*C:(r+1)*C]+b"" for r in range(R)])+bd
 sr,sc=divmod(si,C);er,ec=divmod(ei,C)
 return W,pd,(sr+1)*W+1+sc,(er+1)*W+1+ec

def _un(W,pd,si,ei):
 st=list(pd);st[si]=1;fr=[si];d=0;D=(-1,1,-W,W)
 while fr:
  if len(fr)==1:
   u=fr[0]
   while True:
    d+=1;nx=-1;nb=None
    for dd in D:
     v=u+dd
     if st[v]==0:
      if v==ei:return d
      st[v]=1
      if nx<0:nx=v
      elif nb is None:nb=[nx,v]
      else:nb.append(v)
    if nb is not None:fr=nb;break
    if nx<0:return -1
    u=nx
   continue
  d+=1;nw=[];ap=nw.append
  for u in fr:
   for dd in D:
    v=u+dd
    if st[v]==0:
     if v==ei:return d
     st[v]=1;ap(v)
  fr=nw
 return -1
''','_bi':'''
def _bi(W,pd,si,ei):
 st=bytearray(pd);di=[0]*len(pd);st[si]=2;st[ei]=3
 qa=[si];qb=[ei];ha=hb=0;la=lb=0;bs=-1;D=(-1,1,-W,W)
 while ha<len(qa) and hb<len(qb):
  if len(qa)-ha<=len(qb)-hb:
   la+=1;en=len(qa);q=qa;ap=q.append;mk=2;om=3;lv=la;h=ha;side=0
  else:
   lb+=1;en=len(qb);q=qb;ap=q.append;mk=3;om=2;lv=lb;h=hb;side=1
  while h<en:
   u=q[h];h+=1
   for dd in D:
    v=u+dd;sv=st[v]
    if sv==0:st[v]=mk;di[v]=lv;ap(v)
    elif sv==om:
     cd=lv+di[v]
     if bs<0 or cd<bs:bs=cd
  if side==0:ha=h
  else:hb=h
  if bs>=0 and la+lb>=bs:return bs
 return bs
''','_cr':'''
from _heapq import heappop,heappush
_PW=[(1<<j)-1 for j in range(256)]
def _cr(R,C,bt,si,ei,er,ec):
 ri=[int(bt[r*C:(r+1)*C],2) for r in range(R)]
 br=[ri[r]&((ri[r-1] if r else 0)|(ri[r+1] if r+1<R else 0)) for r in range(R)]
 br[er]|=1<<(C-1-ec)
 bn=[br[r]|~ri[r] for r in range(R)]
 ci=[None]*C;bc=[None]*C;pw=_PW if R<256 and C<256 else [(1<<j)-1 for j in range((R if R>C else C)+1)]
 di=[1<<30]*(R*C);di[si]=0;sh=(R*C).bit_length();mk=(1<<sh)-1;pq=[si];pops=0;hp=heappush;ho=heappop
 while pq:
  ky=ho(pq);d=ky>>sh;u=ky&mk
  if u==ei:return d
  if di[u]!=d:continue
  pops+=1
  if pops>3000:return None
  r,c=divmod(u,C)
  bv=bc[c]
  if bv is None:
   cs=[]
   for cc in (c-1,c,c+1):
    if cc<0 or cc>=C:cs.append(0);continue
    v=ci[cc]
    if v is None:v=int(bt[cc::C][::-1],2);ci[cc]=v
    cs.append(v)
   bv=cs[1]&(cs[0]|cs[2])
   if c==ec:bv|=1<<er
   bc[c]=bv;cc=cs[1]
  else:cc=ci[c]
  for dr in (0,1):
   if dr:L=bv|~cc;B=bv;j=r;base=c;step=C
   else:L=bn[r];B=br[r];j=C-1-c;base=r*C+C-1;step=-1
   x=L&pw[j]
   if x:
    tj=x.bit_length()-1
    if not (B>>tj)&1:tj+=1
    t=base+step*tj;td=d+j-tj
    if td<di[t]:di[t]=td;hp(pq,(td<<sh)|t)
   x=L&~pw[j+1]
   if x:
    tj=(x&-x).bit_length()-1
    if not (B>>tj)&1:tj-=1
    t=base+step*tj;td=d+tj-j
    if td<di[t]:di[t]=td;hp(pq,(td<<sh)|t)
 return -1
''','_fb':'''
def _fb(W,o,sb,eb,mh):
 f=eb;av=o^eb;d=0;a=-1
 while f:
  d+=1;f1=((f<<1)|(f>>1)|(f<<W)|(f>>W))&av;av^=f1
  if d>=mh and f1&sb:a=d;break
  d+=1;f=((f1<<1)|(f1>>1)|(f1<<W)|(f1>>W))&av
  if d>=mh and f&sb:a=d;break
  av^=f
  if not f1:a=-1;break
  if d>600 and f.bit_count()<=16:a=None;break
 else:a=-1
 return a
''','_rs':'''
def _rs(R,C,rows,jn,si,ei,W,sp,ep):
 a=R//2-2;a=0 if a<0 else R-5 if a>R-5 else a
 so=int((b'#'*(W-C)).join(rows[a:a+5][::-1]).translate(_T),2)
 p=(so<<1)&so;q=(so>>1)&so;rr=(so<<W)&so;ss=(so>>W)&so
 mk=((1<<C)-1)*(1+(1<<W)+(1<<(2*W)))<<W
 jc=((((p&q)&(rr|ss))|((rr&ss)&(p|q)))&mk).bit_count();oc=(so&mk).bit_count()
 if jc*25<oc:return (so.bit_count()*R<=4500,)
 a=_tr('_pk')(W,0,sp,ep,jc,oc,(b'#'*(W-C)).join(rows[::-1]).translate(_T))
 if a is not None:return a
 W2,g,sx,ex=_tr('_pp')(R,C,jn,si,ei);return _tr('_bi')(W2,g,sx,ex)
'''}
if __name__=='__main__':
 idr=os.environ.get('INPUT_DIR','/input');odr=os.environ.get('OUTPUT_DIR','/output');nm=None
 for e in os.listdir(idr):
  if e.endswith('.in'):nm=e;break
 if nm is not None:
  fd=os.open(idr+'/'+nm,os.O_RDONLY);ch=[]
  while True:
   b=os.read(fd,1<<20)
   if not b:break
   ch.append(b)
  os.close(fd);rs=solve(b''.join(ch))
  try:fd=os.open(odr+'/'+nm[:-3]+'.out',os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o644)
  except OSError:
   os.makedirs(odr);fd=os.open(odr+'/'+nm[:-3]+'.out',os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o644)
  os.write(fd,rs);os.close(fd)
 os._exit(0)
