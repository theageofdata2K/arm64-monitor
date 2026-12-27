"""Every word is an act: one complete program as bits, words, meaning and exact execution counts."""
import numpy as np,cv2
from emu import *
from font import text,width as wid
MEAN="""MAGIC NUMBER, LOW HALF|ROW = 0|HEIGHT = 232|MAGIC NUMBER, HIGH HALF|FAR WEIGHT = -7|NEAR WEIGHT = 18|GO TO FIRST ROW|NEXT ROW|ROW 232 REACHED?|YES: FINISHED|FIND ROW IN MEMORY|COLUMN = 0|ROW + 232, FOR WRAPPING|START 4 PIXELS LEFT|GO TO FIRST PIXEL|IS THE SUM ABOVE 0?|MOVE THE VIEW RIGHT|YES = 1, NO = 0|WRITE THE PIXEL|NEXT COLUMN|COLUMN 128 REACHED?|YES: NEXT ROW|SUM = 0|LOOK 4 ROWS UP|GO LOOK|LOOK ONE ROW DOWN|PAST 4 ROWS DOWN?|YES: DECIDE THE PIXEL|ROW OF THE NEIGHBOUR|LOOK 4 PIXELS LEFT|COLUMN OF THE NEIGHBOUR|DIVIDE BY 232, PART 1|DIVIDE BY 232, PART 2|KEEP THE REMAINDER|ROW DISTANCE SQUARED|ROW TIMES 128|GO MEASURE|LOOK ONE PIXEL RIGHT|NEXT NEIGHBOUR COLUMN|PAST 4 PIXELS RIGHT?|YES: NEXT ROW DOWN|DISTANCE SQUARED|FARTHER THAN 20?|YES: SKIP IT|WRAP COLUMN AT 128|CLOSER THAN 6?|FIND NEIGHBOUR|CHOOSE NEAR OR FAR|READ THE NEIGHBOUR|ADD IT TO THE SUM|GO AGAIN|RETURN""".split('|')
m=M(); a,n=m.sym['neural']; N=n//4; assert N==52==len(MEAN)
cnt=np.zeros(N,int)
def blk(u,ad,sz,_):
  i=(ad-a)//4
  if 0<=i<N: cnt[i:i+sz//4]+=1
A,B=0x120000,0x140000; m.u.mem_write(B,np.random.default_rng(3).integers(0,2,29696,np.uint8).tobytes())
h=m.u.hook_add(UC_HOOK_BLOCK,blk); m.call('neural',A,B); m.u.emu_start(m.pc,RET); m.u.hook_del(h); tot=int(cnt.sum()); 

X=40;R=1040
def sheet(H,path,feed):
  im=np.zeros((H,1080),np.uint8)
  txt=lambda t,x,y,z: text(im,t,x,y,z)
  rt=lambda t,x,y,z: txt(t,x-wid(t,z),y,z)
  mw=0
  if feed: # 4:5
    txt('EVERY WORD IS AN ACT.',X,38,9)
    txt('ONE COMPLETE PROGRAM IN ARM64. 52 WORDS, 208 BYTES.',X,102,4)
    txt('IT LOOKS AT EVERY PIXEL AND ITS NEIGHBOURS,',X,130,4)
    txt('THEN DECIDES: BLACK OR WHITE.',X,158,4)
    c=[X,98,366,632]
    for t,x in zip(['ADDR','32 BITS','WORD','WHAT IT DOES'],c): txt(t,x,200,3)
    rt('TIMES RUN',R,200,3); im[221:224,X:R]=255
    y0=234;P=18; mw=0
    for i in range(N):
      y=y0+i*P; d=m.dis(a+4*i); hi=i==39
      if hi: im[y-2:y+17,X-6:R+6]=0
      txt('%04X'%(d[0]&65535),c[0],y,3)
      for j in range(32):
        if d[1]>>(31-j)&1: im[y-1:y+P-1,c[1]+j*8:c[1]+j*8+8]=255
      t=d[2].strip(); assert wid(t,3)<c[3]-c[2]-6,t; txt(t,c[2],y,3); mw=max(mw,c[3]+wid(MEAN[i],3)); txt(MEAN[i],c[3],y,3); rt(format(int(cnt[i]),','),R,y,3)
      if hi: k=im[y-2:y+17,X-6:R+6]; k[:]=255-k
    y=y0+N*P+2; im[y:y+3,X:R]=255; txt('ONE PASS',X,y+11,3); rt(format(tot,',')+' WORDS EXECUTED',R,y+11,3); 
    y=y+38; w=0x7100149F; C=R-X; cw=31; x=X
    for j in range(32):
      if w>>(31-j)&1: im[y:y+36,X+j*cw:X+j*cw+cw]=255
    for k,l,v in [(10,'VERB','COMPARE'),(12,'NUMBER','5'),(5,'SOURCE','W4'),(5,'RESULT','NOWHERE')]:
      im[y+44:y+48,x:x+k*cw-10]=255; txt(l,x,y+56,3); txt(v,x,y+76,4); x+=k*cw

  else: # 9:16
    txt('EVERY WORD IS AN ACT.',X,186,9)
    txt('ONE COMPLETE PROGRAM IN ARM64. 52 WORDS, 208 BYTES.',X,254,4)
    txt('IT LOOKS AT EVERY PIXEL AND ITS NEIGHBOURS,',X,284,4)
    txt('THEN DECIDES: BLACK OR WHITE.',X,314,4)
    c=[X,98,366,632]
    for t,x in zip(['ADDR','32 BITS','WORD','WHAT IT DOES'],c): txt(t,x,356,3)
    rt('TIMES RUN',R,356,3); im[378:381,X:R]=255
    y0=390;P=22; mw=0
    for i in range(N):
      y=y0+i*P; d=m.dis(a+4*i); hi=i==39
      if hi: im[y-4:y+19,X-6:R+6]=0
      txt('%04X'%(d[0]&65535),c[0],y,3)
      for j in range(32):
        if d[1]>>(31-j)&1: im[y-3:y+P-3,c[1]+j*8:c[1]+j*8+8]=255
      t=d[2].strip(); assert wid(t,3)<c[3]-c[2]-6,t; txt(t,c[2],y,3); mw=max(mw,c[3]+wid(MEAN[i],3)); txt(MEAN[i],c[3],y,3); rt(format(int(cnt[i]),','),R,y,3)
      if hi: k=im[y-4:y+19,X-6:R+6]; k[:]=255-k
    y=y0+N*P+4; im[y:y+3,X:R]=255; txt('ONE PASS',X,y+12,3); rt(format(tot,',')+' WORDS EXECUTED',R,y+12,3); 
    y=y+44; w=0x7100149F; C=R-X; cw=31; x=X
    for j in range(32):
      if w>>(31-j)&1: im[y:y+44,X+j*cw:X+j*cw+cw]=255
    for k,l,v in [(10,'VERB','COMPARE'),(12,'NUMBER','5'),(5,'SOURCE','W4'),(5,'RESULT','NOWHERE')]:
      im[y+54:y+58,x:x+k*cw-10]=255; txt(l,x,y+68,3); txt(v,x,y+90,4); x+=k*cw

  cv2.imwrite(path,im.repeat(2,0).repeat(2,1) if feed else im)
sheet(1920,'build/sheet_story.png',False)
sheet(1350,'build/sheet_feed.png',True)
