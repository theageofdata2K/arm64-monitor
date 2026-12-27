"""Synthesizes the soundtrack from the traced instructions and memory bytes."""
import numpy as np,pickle,wave
from scipy.signal import butter,sosfilt
SR=48000;B=.4375;S=B/4;N=7*SR; L=np.zeros((N+SR,2)); SIDE=np.ones(N+SR)
F=pickle.load(open('build/events.pkl','rb'));CODE,words=pickle.load(open('build/code.pkl','rb')); R=np.random.default_rng(3)
SCL=[0,1,3,5,7,8,10] # phrygian, root A
def hz(i,o=0): return 55*2**(o+i//7+SCL[i%7]/12)
def T(d): return np.arange(int(d*SR))/SR
def put(t,x,v,p=0):
  i=int(t*SR); x=x[:N+SR-i]*v; f=min(len(x),96); x=x.copy(); x[-f:]*=np.linspace(1,0,f)
  L[i:i+len(x),0]+=x*np.cos((p+1)*np.pi/4)*1.41; L[i:i+len(x),1]+=x*np.sin((p+1)*np.pi/4)*1.41
def sq(f,d,duty=.5,dec=8,sl=0):
  t=T(d); ph=np.cumsum(np.broadcast_to(f*np.exp(sl*t),t.shape))/SR
  return (np.where(ph%1<duty,1.,-1.)-(2*duty-1))*np.exp(-dec*t)
def crush(x,h=6,q=16): return np.round(np.repeat(x[::h],h)[:len(x)]*q)/q
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def hp(x,a): return sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
def kick(t,v=.8):
  q=T(.24); put(t,np.tanh(2.2*np.sin(2*np.pi*(48*q+5.2*(1-np.exp(-q*42)))))*np.exp(-q*13),v)
  i=int(t*SR); n=int(.16*SR); SIDE[i:i+n]=np.minimum(SIDE[i:i+n],np.linspace(.35,1,n))
def snare(t,v=.3): q=T(.16); put(t,crush(hp(R.uniform(-1,1,len(q)),900),5,8)*np.exp(-q*24)+.5*np.sin(2*np.pi*190*q)*np.exp(-q*30),v)
def hat(t,v,p=0): q=T(.035); put(t,hp(R.uniform(-1,1,len(q)),7000)*np.exp(-q*110),v,p)
def pcm(t,data,rate,d,v,p=0,lo=250,hi=6000): # RAM bytes played as raw 8 bit samples
  a=np.frombuffer(data,np.int8)/128.; x=a[(np.arange(int(d*SR))*rate/SR).astype(int)%len(a)]; x=bp(x,lo,hi); put(t,x*np.minimum(1,np.linspace(8,0,len(x))),v,p)
def fr(t): return F[min(209,int(t*30+1e-6))]
def h(t,i): tr=fr(t)['tr']; return tr[i%len(tr)][1]
# boot: one note per executed instruction, pitch from its 32 bits
for i in range(8):
  w=CODE[i][1]; t=i*S*2/2; n=(w>>5)%7+(w%3)*7
  put(t,crush(sq(hz(n,2),.10,.25,22)),.22,(-1)**i*.35)
  for j in range(32):
    if w>>(31-j)&1: put(t+j*.0026,sq(2200+j*70,.002,.5,0),.035,j/16-1)
q=T(.42); put(.455,crush(hp(R.uniform(-1,1,len(q)),500),4)*(q/.42)**3,.16)
# impact
q=T(1.1); put(2*B,np.sin(2*np.pi*(41*q+9*(1-np.exp(-q*14))))*np.exp(-q*3.2),.6)
for e in range(5): put((2+e*.75)*B,sq(hz(7+e*2,3),.3,.5,11,-1.2),.15*.8**e,(-1)**e*.7)
root=[0,0,0,0,1,1,5,5,0,0,6,6,0,1,0]
for b in range(2,14):
  t=b*B; kick(t); 
  if b%2: snare(t)
  if b>=12: kick(t+.75*B,.5); snare(t+.5*B,.16)
  for i in range(4): hat(t+i*S,.13 if i%2 else .07,.4*(-1)**i)
  for i in (1,2,3): x=sq(hz(root[b],1 if i==2 else 0),S*.95,.35,7); put(t+i*S,np.tanh(1.5*sosfilt(butter(2,900,fs=SR,output='sos'),x)),.34)
for k in range(8,58):
  t=k*S;b=k/4; nm=F[min(209,int(t*30)+1)]['name']; ram=fr(t)['ram']; w=h(t,k); n=(w>>5)%14; ro=root[int(b)]
  al=nm=='ALL'
  if al: nm=['TOUCH','GLASS','NEURAL','CIPHER','RADIO'][k%5]
  if nm=='TOUCH': put(t,sq(hz(ro+n,2),.12,.5,26,-6),.07,.5*(-1)**k)
  if nm=='GLASS':
    for j in range(3): put(t+j*S/3,sq(hz(ro+[0,2,4,7][(k+j)%4]+n%7,3),.05,.125,34),.075,j*.7-.7)
  if nm=='NEURAL':
    u=min(1,(b-6)/2)if not al else 1; q=T(S); c=sum(np.sin(2*np.pi*hz(5+j,2)*q*(1+.004*j)) for j in(0,2,4,6))/3
    put(t,crush(np.tanh(2*(u*c+(1-u)*bp(R.uniform(-1,1,len(q)),300,2500)*1.6)),10-int(6*u))*np.exp(-9*q),.14,.4*(-1)**k)
  if nm=='CIPHER':
    u=min(1,(b-8)/2) if not al else .5; put(t,sq(hz(7+[0,4,2,7,4,9,7,11][k%8],2),.16,.5,10),.03+.05*u,.3*(-1)**k)
    pcm(t,ram[int(u*9000):],11025,S*.8,.30*(1-u*.8))
  if nm=='RADIO':
    for j in range(8): put(t+j*S/8,np.sin(2*np.pi*(1200 if w>>j&1 else 2200)*T(S/8)),.07,(j/4-1)*.8)
  if nm!='CIPHER': pcm(t,ram[4000+k*37:],[8000,11025,5512,16000][k%4],S*.6,.10,.6*(-1)**k)
for k in range(8,58):  # instruction words as 32 one bit clicks per sixteenth
  t0=k*S; w=h(t0,k*3+1); dens=32 if k>=48 else 16
  for j in range(dens):
    if w>>(31-j)&1: put(t0+j*S/dens,sq([3100,4700,6200,7900][(w>>(j%13))&3],.0016,.5,0),.085,(j%8)/3.5-1)
  pcm(t0,fr(t0)['ram'][(k*211)%9000:],[22050,32000,16000,44100][k%4],S*.9,.07,.8*(-1)**k,1500,11000)
kick(14*B)
for j in range(8): snare(14*B+j*S/4,.10+.025*j)
q=T(.52); f=900*np.exp(-6.5*q)+28; ph=np.cumsum(f)/SR; put(14.5*B,crush(np.where(ph%1<.5,1.,-1.),5)*np.linspace(1,.1,len(q)),.26)
kick(14.5*B,.9); pcm(14.5*B,F[190]['ram'],9000,.3,.2)
put(15.4*B,sq(hz(7,3),.12,.5,30),.13); put(15.4*B+.09,sq(hz(11,3),.16,.5,24),.10)
x=np.tanh(L[:N]*1.15); x=sosfilt(butter(2,30,'high',fs=SR,output='sos'),x,axis=0); x*=.84/np.abs(x).max(); x[-480:]*=np.linspace(1,0,480)[:,None]
w=wave.open('build/audio.wav','wb'); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
