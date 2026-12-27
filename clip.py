"""Runs the six programs frame by frame and draws their memory. 210 frames, 30 fps."""
import sys,subprocess,pickle,math,numpy as np,cv2
from emu import *
from font import grid
W,H=360,640; FB=lambda b:int(round(b*13.125)); NF=210
def paste(im,x,y,w,h,b):
  b=b[:h,:w]; im[y:y+b.shape[0],x:x+b.shape[1]]=b
wbits=lambda ws:np.unpackbits(np.array(ws,'>u4').view(np.uint8)).reshape(-1,32).astype(bool)
m=M();u=m.u;RAM=0x100000;KEY=0x200000;SPR=0x210000;rng=np.random.default_rng(1975)
u.mem_write(KEY,rng.bytes(64))
c0=m.sym['touch'][0]; c1=sum(m.sym['sleep_']); NI=(c1-c0)//4; PROG=[m.dis(c0+4*i) for i in range(NI)]; CB=bytes(u.mem_read(c0,NI*4))
u.mem_write(SPR,CB[:512])
# plaintext of the cipher: the program itself, one bit one pixel, words side by side
pw=wbits([p[1] for p in PROG]); MSG=np.zeros((464,256),bool)
for c in range(8): MSG[:,c*32:c*32+32]=pw[(np.arange(464)//(1+c%4)+c*41)%NI]
MSG=np.packbits(MSG,axis=1).tobytes()
def bits(a=RAM): return np.unpackbits(np.frombuffer(bytes(u.mem_read(a,14848)),np.uint8)).reshape(464,256).astype(bool)
def fin():
  while m.run(400000): pass
SC=[(0,2,'CODE'),(2,4,'TOUCH'),(4,6,'GLASS'),(6,8,'NEURAL'),(8,10,'CIPHER'),(10,12,'RADIO'),(12,14.5,'ALL'),(14.5,16,'SLEEP')]
regs=lambda:[u.reg_read(UC_ARM64_REG_X0+i) for i in range(28)]
NT=420
def step(name,k,a,nt=NT):
  if name=='TOUCH': m.call('touch',a,2+k)
  if name=='GLASS': an=.2+k*.035; s=1500+2300*abs(math.sin(k*.06)); m.call('glass',a,int(s*math.cos(an)),int(s*math.sin(an)),SPR)
  if name=='RADIO': m.call('radio',a,5+k)
  m.run(3000+k*977); tr=m.trace(nt); rg=regs(); fin(); return tr,rg
ns=[0x120000,0x140000]
def ninit(src):
  g=(src[::2,::2]^(rng.random((232,128))<.45)).astype(np.uint8).tobytes(); [u.mem_write(a,g) for a in ns]
def nview(a): return np.frombuffer(bytes(u.mem_read(a,29696)),np.uint8).reshape(232,128)>0
def nwrap(v): # four phases of the layer side by side at 1:1
  return np.vstack([np.hstack([v,~v[:,::-1]]),np.hstack([v[::-1],v])])
def cipher_setup(a): u.mem_write(a,MSG); m.call('cipher',a,232,KEY); fin()
F=[]; tot=0
m.call('touch',RAM,3); CODE=m.trace(8); fin()
for f in range(NF):
  s,(a,b,name)=next((i,x) for i,x in enumerate(SC) if FB(x[0])<=f<FB(x[1])); k=f-FB(a); n=FB(b)-FB(a); d=dict(s=s,name=name,k=k,n=n)
  if name=='CIPHER' and k==0: cipher_setup(RAM); m.call('cipher',RAM,232,KEY)
  if name=='ALL' and k==0: cipher_setup(0x180000)
  o=m.ops
  if name in('TOUCH','GLASS','RADIO'): d['tr'],d['rg']=step(name,k,RAM); d['b']=bits()
  elif name=='NEURAL':
    if k==0: ninit(F[-1]['b']); m.call('neural',*ns)
    m.run(12_000_000)
    if m.pc==RET: ns.reverse(); u.mem_write(ns[0],bytes(u.mem_read(ns[1],29696))); m.call('neural',*ns); m.run(5000)
    d['tr']=m.trace(NT); d['rg']=regs(); d['b']=nwrap(nview(ns[0]))
  elif name=='CIPHER':
    m.run(12000); d['tr']=m.trace(NT); d['rg']=regs()
    if len(d['tr'])<NT: d['tr']=F[-1]['tr']
    d['b']=bits()
  elif name=='ALL':
    q=[]
    t1,r1=step('TOUCH',k+8,0x150000,120); q.append(bits(0x150000))
    t2,_=step('GLASS',k+30,0x154000,120); q.append(bits(0x154000))
    if k==0: ninit(q[1])
    m.call('neural',*ns); m.run(9000); t3=m.trace(120); fin(); ns.reverse(); q.append(nwrap(nview(ns[1])))
    if k%11==0: m.call('cipher',0x180000,232,KEY); fin()
    q.append(bits(0x180000)); m.call('cipher',0x190000,8,KEY); m.run(900+k*31); t4=m.trace(60); fin()
    t5,_=step('RADIO',k+30,0x160000,60); q.append(bits(0x160000))
    d.update(q=q,tr=t1+t2+t3+t4+t5,rg=r1)
  if name=='SLEEP': d['tr']=F[-1]['tr'][:9] if k==0 else F[-1]['tr']
  tot+=m.ops-o if name!='CODE' else (tot==0)*len(CODE); d['ops']=tot; F.append(d)
def sleep_frames():
  """the last picture becomes RAM, the erase loop runs over it"""
  global tot
  last=draw(FB(14.5)-1); u.mem_write(0x300000,np.packbits(last,axis=1).tobytes()); m.call('sleep_',0x300000,0x300000+28800)
  for f in range(FB(14.5),NF):
    o=m.ops; m.run(760); t=m.trace(8); tot+=m.ops-o; d=F[f]; d['done']=m.pc==RET
    d['tr']=t if len(t)>1 else F[f-1]['tr']; d['ops']=tot
    d['b']=np.unpackbits(np.frombuffer(bytes(u.mem_read(0x300000,28800)),np.uint8)).reshape(640,360).astype(bool)
# ---- modules
def M_dis(d,w,h,o=0):
  R=h//6; sh=(d['k']*3)%60; t=d['tr'][o+sh:o+sh+R] or d['tr'][:R]; c=w//4
  if c>=30:
    nc=max(1,w//170); cw=w//nc; out=np.zeros((R*6,w),bool); tt=d['tr']
    for j in range(nc):
      p=[tt[(o+sh+j*R+i)%len(tt)] for i in range(R)]; g=grid(['%04X %08X %s'%(q[0]&0xffff,q[1],q[2]) for q in p],31)
      x=j*cw; paste(out,x,0,min(124,cw),R*6,g); z=max(0,cw-126)
      if z>=32:
        bb=wbits([q[1] for q in p]).repeat(6,0).repeat(z//32,1); paste(out,x+126,0,z,R*6,bb)
      r=(d['k']+j*7)%R; out[r*6:r*6+6,x:x+cw-2]^=True
    return out
  if c>=20: L=['%04X %s'%(p[0]&0xffff,p[2]) for p in t]
  else: L=[p[2] for p in t]
  g=grid(L,c); r=d['k']%max(1,len(L)); g[r*6:r*6+6]^=True; return g
def M_bin(d,w,h,o=0):
  out=np.zeros((h,w),bool); t=wbits([p[1] for p in d['tr']])
  for i in range((w+2)//34+1):
    x=i*34; c=t[(np.arange(h)+i*h+d['k']*4+o)%len(t)]; e=min(32,w-x)
    if e>0: out[:,x:x+e]=c[:,:e]
  return out
def ramb(d): return np.packbits(d['b'] if 'b' in d else d['q'][d['k']//13%5]).tobytes()
def M_hex(d,w,h,o=0):
  R=h//6;c=w//4; nb=max(2,(c-5)//2); a=ramb(d); st=(d['k']*nb*2+o*64+4000)%14000
  return grid(['%04X '%((st+i*nb)%14848)+(a+a)[st+i*nb:st+i*nb+nb].hex().upper() for i in range(R)],c)
def M_reg(d,w,h,o=0):
  out=np.zeros((h,w),bool); rg=d['rg']; t=grid(['X%02d %08X'%(i%28,rg[i%28]&0xffffffff) for i in range(h//6)],13)
  paste(out,0,0,w,h,t); b=wbits([rg[i%28]&0xffffffff for i in range(h//6)]).repeat(6,0); z=max(1,(w-54)//32)
  if w>70: paste(out,54,0,w-54,h,b.repeat(z,1))
  out[5::6,54:]=0; return out
def M_mem(d,w,h,o=0,z=1,q=None):
  b=d['q'][q%5] if 'q' in d else d['b']; b=np.roll(b,(-(o*37)%464,-(o*53)%256),(0,1))
  hh,ww=-(-h//z),-(-w//z); y0=max(0,(464-hh)//2); x0=max(0,(256-ww)//2)
  b=np.tile(b,(2,2))[y0:y0+hh,x0:x0+ww]; return b.repeat(z,0).repeat(z,1)
FN=dict(d=M_dis,b=M_bin,h=M_hex,r=M_reg)
# (x,y,w,h,module,invert)
LAY=[
 [(0,0,256,464,'m1',0),(258,0,102,300,'b',0),(258,302,102,162,'h',1),(0,466,180,174,'d',0),(182,466,178,174,'r',0)],
 [(0,0,100,640,'d',1),(102,0,258,212,'m2',0),(102,214,256,340,'m1',0),(102,556,136,84,'h',0),(240,556,120,84,'b',1)],
 [(0,0,360,120,'h',0),(0,122,66,400,'b',0),(68,122,226,400,'m1',0),(296,122,64,400,'b',1),(0,524,360,116,'d',0)],
 [(0,0,178,318,'m1',0),(180,0,180,318,'d',0),(0,320,180,320,'h',1),(182,320,178,320,'m4',0)],
 [(0,0,360,400,'m1',0),(0,402,118,238,'d',1),(120,402,100,238,'b',0),(222,402,138,238,'h',0)],
]
SEQ={2:0,3:3,4:4,5:1,6:2,7:0,8:4,9:1,10:0,11:3}
def tag(im,x,y,s):
  g=grid([s],len(s)); im[y:y+8,x:x+len(s)*4+3]=True; im[y+2:y+8,x+2:x+2+len(s)*4]=~g
def shear(im,k,seed):
  if k>3: return im
  r=np.random.default_rng(seed*50+k); o=im.copy(); y=0
  while y<H: h=int(r.integers(2,34)); o[y:y+h]=np.roll(im[y:y+h],int(r.integers(-80,80)*(1-k/4)),1); y+=h
  return o
def draw(f):
  d=F[f];k,n,name=d['k'],d['n'],d['name']; im=np.zeros((H,W),bool); bt=max(b for b in range(16) if FB(b)<=f); kb=f-FB(bt)
  if name=='CODE': # whole program on one page, words turn into text while the first eight instructions run
    st=min(7,k*8//n); hit={p[0] for p in CODE[:st+1]}; R=106; e=int((k+1)/n*(4*R)); 
    for i in range(4*R):
      p=PROG[i%NI]; c,r=divmod(i,R); x,y=c*90+1,r*6+2
      if i<e: g=grid(['%04X %s'%(p[0]&0xffff,p[2])],22)
      else: g=np.pad(wbits([p[1]]).repeat(5,0).repeat(2,1),((0,1),(12,12)))
      if p[0] in hit and i<NI: g=~g
      if e<=i<e+3: g[:]=True
      im[y:y+6,x:x+88]=g
    return im
  if name=='SLEEP':
    im=d['b'].copy()
    if d['done']:
      if (f-FB(15.4))//7%2==0 or f>NF-5: im[316:324,176:184]=True
      paste(im,2,632,300,6,grid(['%07X WFI  %s OPS'%(d['tr'][-1][0],format(d['ops'],','))],60))
    return im
  if name=='ALL':
    lv=min(2,bt-12); cw,ch=[(120,128),(90,80),(60,64)][lv]; mods='mdmbmhmrmb'
    for j in range(H//ch):
      for i in range(W//cw):
        q=(i*3+j*2+bt*4)%10; c=mods[q]; w,h=cw-2,ch-2; o=i*7+j*3
        if c=='m': b=M_mem(d,w,h,o,[1,1,2][(i+j)%3],i+j*2+bt)
        else: b=FN[c](d,w,h,o)
        c=np.zeros((h,w),bool); paste(c,0,0,w,h,b)
        if (i*5+j*3+bt)%7==0: c=~c
        im[j*ch:j*ch+h,i*cw:i*cw+w]=c
    tag(im,0,0,'ALL %s OPS'%format(d['ops'],',')); return shear(im,kb,bt)
  L=LAY[SEQ[bt]]; fx=bt%4==3; fy=bt%4==2
  for x,y,w,h,c,inv in L:
    if fx: x=W-x-w
    if fy: y=H-y-h
    z=1
    if c[0]=='m':
      z=int(c[1])*([4,4,2,2][kb] if kb<4 and bt%2==0 else 1); b=M_mem(d,w,h,0,z)
    else: b=FN[c](d,w,h)
    t=np.zeros((h,w),bool); paste(t,0,0,w,h,b); im[y:y+h,x:x+w]=~t if inv else t
    if c=='m1': tag(im,x,y,'%s %07X %s OPS'%(name,d['tr'][0][0],format(d['ops'],',')))
  return shear(im,kb,bt)
sleep_frames()
print('ops',tot,'NI',NI)
pickle.dump([dict(name=d['name'],k=d['k'],n=d['n'],tr=d.get('tr'),ram=ramb(d) if 'b' in d or 'q' in d else CB) for d in F],open('build/events.pkl','wb')); pickle.dump((CODE,[]),open('build/code.pkl','wb'))
up=lambda i:(i*np.uint8(255)).repeat(3,0).repeat(3,1)
if len(sys.argv)>1: # python3 clip.py 14 38 48  ->  still frames
  for x in sys.argv[1:]: cv2.imwrite('build/frame_%03d.png'%int(x),up(draw(int(x))))
else:
  p=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt gray -s 1080x1920 -r 30 -i - -c:v libx264 -crf 17 -preset veryfast -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -pix_fmt yuv420p build/video.mp4'.split(),stdin=subprocess.PIPE)
  for f in range(NF): p.stdin.write(up(draw(f)).tobytes())
  p.stdin.close(); p.wait()
