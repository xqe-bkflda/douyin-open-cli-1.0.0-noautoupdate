# -*- coding: utf-8 -*-
"""把 douyin-open-cli v1.0.0 的自动静默更新彻底关掉。

两处改动：
1. patch (*Client).Automatic @ 0x73c1a0：函数序言清零栈后直接 jmp 到
   0x73c8ec 的"零值 Status + nil error"返回路径，跳过 Daily() 检查与 install。
2. 不写安装 receipt（.douyin-open-cli-install）—— self update / Automatic
   都靠它定位二进制和 Skill；没有 receipt，任何更新路径都报"未受管理"。

只改 Automatic，不动 Check/Install —— 显式 self update 的能力保留在代码里，
但没有 receipt 时它会安全地提示手动重装，不会替换文件。
"""
import shutil, hashlib, os, struct

SRC = '/root/workspace/douyin-cli-re/extracted/douyin-open-cli-1.0.0-linux-amd64/douyin-open-cli'
DST = '/root/workspace/douyin-cli-re/patched/douyin-open-cli-noautoupdate'

os.makedirs(os.path.dirname(DST), exist_ok=True)
shutil.copy2(SRC, DST)

data = bytearray(open(DST, 'rb').read())

# ELF .text: vaddr 0x401000 -> fileoff 0x1000, delta 0x400000
VA_PATCH = 0x73c1ff          # Automatic 序言末尾的 nop，Daily call 之前
TARGET   = 0x73c8ec          # 零值 Status + nil error 返回路径
FILE_OFF = VA_PATCH - 0x400000

orig = bytes(data[FILE_OFF:FILE_OFF+7])
print('原字节 @ 0x%08x: %s' % (VA_PATCH, orig.hex(' ')))
assert orig[:1] == b'\x90', '期望 0x73c1ff 是 nop'
assert orig[1:2] == b'\xe8', '期望 0x73c200 是 call Daily'

rel = TARGET - (VA_PATCH + 5)
jmp = b'\xe9' + struct.pack('<i', rel)
data[FILE_OFF:FILE_OFF+5] = jmp

open(DST, 'wb').write(data)
os.chmod(DST, 0o755)

print('patch: jmp 0x%x (rel 0x%x) -> %s' % (TARGET, rel, jmp.hex(' ')))
print('新字节 @ 0x%08x: %s' % (VA_PATCH, bytes(data[FILE_OFF:FILE_OFF+7]).hex(' ')))
print('原 SHA256:', hashlib.sha256(open(SRC,'rb').read()).hexdigest())
print('新 SHA256:', hashlib.sha256(data).hexdigest())
print('已写入:', DST)
