"""ARM64 machine: loads the compiled programs into Unicorn, runs, traces and counts them."""
from unicorn import *; from unicorn.arm64_const import *; from capstone import *
import struct
d=open('build/programs.elf','rb').read()
RET=0x700000
class M:
  def __init__(s):
    s.u=Uc(UC_ARCH_ARM64,UC_MODE_ARM); s.u.mem_map(0,0x2000000)
    po,=struct.unpack_from('<Q',d,32); so,=struct.unpack_from('<Q',d,40); n,=struct.unpack_from('<H',d,56); sn,sx=struct.unpack_from('<HH',d,60)
    for i in range(n):
      ty,fl,of,va,pa,fs,ms,al=struct.unpack_from('<IIQQQQQQ',d,po+56*i)
      if ty==1 and True: s.u.mem_write(va,d[of:of+fs])
    s.sym={}
    for i in range(sn):
      h=struct.unpack_from('<IIQQQQIIQQ',d,so+64*i)
      if h[1]==2:
        st=struct.unpack_from('<IIQQQQIIQQ',d,so+64*h[6])
        for k in range(h[5]//24):
          nm,inf,oth,shx,val,sz=struct.unpack_from('<IBBHQQ',d,h[4]+24*k)
          e=d.index(b'\0',st[4]+nm); s.sym[d[st[4]+nm:e].decode()]=(val,sz)
    s.u.mem_write(RET,bytes.fromhex('9c070091ffffff17')); s.dc={}; s.cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM); s.pc=RET; s.ops=0
  def call(s,f,*a):
    for i,v in enumerate(a): s.u.reg_write(UC_ARM64_REG_X0+i,v&0xffffffffffffffff)
    s.u.reg_write(UC_ARM64_REG_SP,0x6f0000); s.u.reg_write(UC_ARM64_REG_X30,RET); s.u.reg_write(UC_ARM64_REG_X28,0); s.pc=s.sym[f][0]
  def run(s,n):
    if s.pc==RET: return False
    s.u.emu_start(s.pc,0x1fffffc,count=n); pc=s.u.reg_read(UC_ARM64_REG_PC); s.ops+=n
    if RET<=pc<RET+8:
      x=s.u.reg_read(UC_ARM64_REG_X28); s.ops-=2*x-(pc==RET+4); pc=RET
    s.pc=pc; return pc!=RET
  def dis(s,pc):
    if pc not in s.dc:
      w=bytes(s.u.mem_read(pc,4)); i=next(s.cs.disasm(w,pc),None)
      s.dc[pc]=(pc,int.from_bytes(w,'little'),(i.mnemonic+' '+i.op_str).upper().replace(', ',',').replace('#','').replace('0X','$') if i else 'UDF')
    return s.dc[pc]
  def trace(s,n):
    out=[]
    while len(out)<n and s.pc!=RET:
      d=s.dis(s.pc); out.append(d)
      if d[2].startswith('WFI'): s.pc=RET; break
      s.run(1)
    return out
