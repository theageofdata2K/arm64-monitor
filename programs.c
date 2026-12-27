typedef unsigned char u8; typedef unsigned u32; typedef int i32;
#define W 256
#define H 464
#define F __attribute__((noinline,used))
static const u8 BAY[64]={0,32,8,40,2,34,10,42,48,16,56,24,50,18,58,26,12,44,4,36,14,46,6,38,60,28,52,20,62,30,54,22,3,35,11,43,1,33,9,41,51,19,59,27,49,17,57,25,15,47,7,39,13,45,5,37,63,31,55,23,61,29,53,21};
F void touch(u8*m,u32 t){ // pressure wave xor address lines
  for(i32 y=0;y<H;y++) for(i32 x=0;x<W;x+=8){ u32 b=0;
    for(i32 k=0;k<8;k++){ i32 dx=x+k-128,dy=y-232; u32 d=dx*dx+dy*dy;
      u32 v=d<t*t*40?((d>>6)-t*5)^((x+k)&y)^((x+k)>>3):((x+k)&y&t)?0:4;
      b=b<<1|((v>>2)&1);} *m++=b; } }
F void glass(u8*m,i32 c,i32 s,const u8*spr){ // rotozoom of hashed sprites
  for(i32 y=0;y<H;y++){ i32 u=(y-218)*-s-128*c, v=(y-218)*c-128*s;
    for(i32 x=0;x<W/8;x++){ u32 b=0; for(i32 k=0;k<8;k++){
      u32 px=(u>>12)&15,py=(v>>12)&15; u32 id=(((u>>16)*7+(v>>16)*13)&15);
      b=b<<1|((spr[id*32+py*2+(px>>3)]>>(7-(px&7)))&1); u+=c;v+=s;} *m++=b; } } }
F void neural(u8*o,const u8*in){ // one convolution, near minus far, threshold
  for(i32 y=0;y<232;y++) for(i32 x=0;x<128;x++){ i32 a=0;
    for(i32 j=-4;j<=4;j++) for(i32 i=-4;i<=4;i++){ i32 r=i*i+j*j; if(r>20)continue;
      i32 q=in[((y+j+232)%232)*128+((x+i)&127)]; a+=r<6?q*18:-q*7; }
    o[y*128+x]=a>0; } }
#define R(a,n) (a<<n|a>>(32-n))
#define Q(a,b,c,d) a+=b;d^=a;d=R(d,16);c+=d;b^=c;b=R(b,12);a+=b;d^=a;d=R(d,8);c+=d;b^=c;b=R(b,7);
F void cipher(u32*m,u32 n,const u32*key){ // real ChaCha20, decrypts RAM in place
  for(u32 c=0;c<n;c++){ u32 x[16]; for(i32 i=0;i<16;i++)x[i]=key[i]; x[12]=c;
    for(i32 i=0;i<10;i++){Q(x[0],x[4],x[8],x[12])Q(x[1],x[5],x[9],x[13])Q(x[2],x[6],x[10],x[14])Q(x[3],x[7],x[11],x[15])
      Q(x[0],x[5],x[10],x[15])Q(x[1],x[6],x[11],x[12])Q(x[2],x[7],x[8],x[13])Q(x[3],x[4],x[9],x[14])}
    for(i32 i=0;i<16;i++) *m++^=x[i]+(i==12?c:key[i]); } }
F void radio(u8*m,u32 t){ // chirp interference
  for(i32 y=0;y<H;y++) for(i32 x=0;x<W;x+=8){ u32 b=0; i32 q=y-218;
    for(i32 k=0;k<8;k++){ i32 p=x+k-128; u32 v=(p*p*(i32)(8+t)+q*q*5+p*q*(i32)t)>>9; b=b<<1|(((v+t*2)>>2^(q*q>>8))&1);} *m++=b; } }
F void sleep_(volatile unsigned long*a,volatile unsigned long*b){ while(a<b){*a++=0;*--b=0;} __asm__("wfi"); }
