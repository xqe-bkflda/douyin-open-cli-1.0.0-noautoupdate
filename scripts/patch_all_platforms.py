# -*- coding: utf-8 -*-
"""6 平台 douyin-open-cli v1.0.0 去自动更新 patch。
把 (*Client).Automatic 序言首次调用(Daily/初始化检查)改成 jmp 到本函数的
"零值 Status + nil error" 返回路径，仅改 4~5 字节，其余逐字节不变。
"""
import os, shutil, hashlib, struct, sys
sys.path.insert(0,'/root/workspace/douyin-cli-re')
from go_pclntab import parse
from capstone import *
from capstone.arm64 import ARM64_INS_BL

BASE='/root/workspace/douyin-cli-re'
EXTRACT=os.path.join(BASE,'extracted')
OUT=os.path.join(BASE,'patched-all-platforms')
os.makedirs(OUT,exist_ok=True)

CFG={
 'darwin-amd64': (0x13313e0,0x1000000,'amd64'),
 'darwin-arm64': (0x1002dd520,0x100000000,'arm64'),
 'linux-amd64':  (0x73c1a0,0x400000,'amd64'),
 'linux-arm64':  (0x2de130,0x10000,'arm64'),
 'windows-amd64':(0x14033a380,0x140000000,'amd64'),
 'windows-arm64':(0x1402d9150,0x140000000,'arm64'),
}
# 已用 qemu 实测验证过的 linux-amd64 落点，保持一致
OVERRIDE={'linux-amd64':0x73c8ec}
NEEDLE='internal/update.(*Client).Automatic'

for plat,(va_s,delta,arch) in CFG.items():
    d='douyin-open-cli-1.0.0-'+plat
    bn='douyin-open-cli.exe' if 'windows' in plat else 'douyin-open-cli'
    src=os.path.join(EXTRACT,d,bn)
    data=bytearray(open(src,'rb').read())
    info,es,hits=parse(bytes(data),NEEDLE)
    if not hits:
        print(plat,'NO SYMBOL');continue
    va=hits[0][0]
    entries=sorted(e[0] for e in es); idx=entries.index(va)
    size=entries[idx+1]-va if idx+1<len(entries) else 4096
    off=va-delta
    md=Cs(CS_ARCH_X86,CS_MODE_64) if arch=='amd64' else Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN)
    md.detail=True
    insns=list(md.disasm(bytes(data[off:off+size]),va))
    firstcall=next((i.address for i in insns if (i.id==ARM64_INS_BL if arch=='arm64' else i.mnemonic=='call')),None)
    if firstcall is None:
        print(plat,'NO CALL');continue
    # 找零值返回路径
    target=None
    if arch=='amd64':
        for i in insns:
            if i.mnemonic=='ret':
                fb=bytes(data[off+i.address-va-28:off+i.address-va])
                ix=fb.find(b'\x45\x31\xc9\x45\x31\xd2')
                if ix>=0:
                    target=i.address-28+ix;break
    else:
        for i in insns:
            if i.mnemonic=='ret':
                fb=bytes(data[off+i.address-va-28:off+i.address-va])
                ix=fb.find(b'\xe6\x03\x1f\xaa')
                if ix>=0:
                    target=i.address-28+ix;break
    if plat in OVERRIDE: target=OVERRIDE[plat]
    if target is None:
        print(plat,'NO TARGET');continue
    # patch 起点：优先用 call 前的 nop（amd64 darwin/linux），否则直接覆盖 call 指令
    if arch=='amd64':
        cand=firstcall-1
        if bytes(data[cand-delta:cand-delta+1])==b'\x90' and bytes(data[firstcall-delta:firstcall-delta+1])==b'\xe8':
            patchva=cand
        else:
            patchva=firstcall
        offp=patchva-delta
        b0=bytes(data[offp:offp+1])
        assert b0==b'\xe8' or (b0==b'\x90' and bytes(data[offp+1:offp+2])==b'\xe8'), (plat,bytes(data[offp:offp+8]).hex(' '))
        jmp=b'\xe9'+struct.pack('<i',target-(patchva+5))
    else:
        patchva=firstcall; offp=patchva-delta
        assert bytes(data[offp+3:offp+4])==b'\x97', (plat,bytes(data[offp:offp+8]).hex(' '))  # bl
        rel=(target-patchva)>>2
        jmp=struct.pack('<I',0x14000000|(rel&0x03ffffff))
    data[offp:offp+len(jmp)]=jmp
    out=os.path.join(OUT,d+'-noautoupdate'+('.exe' if 'windows' in plat else ''))
    shutil.copy2(src,out);open(out,'wb').write(data);os.chmod(out,0o755)
    print('%s: va=0x%x size=%d call@0x%x patch@0x%x -> 0x%x bytes=%s sha %s->%s'%(
        plat,va,size,firstcall,patchva,target,jmp.hex(' '),
        hashlib.sha256(open(src,'rb').read()).hexdigest()[:12],hashlib.sha256(data).hexdigest()[:12]))
