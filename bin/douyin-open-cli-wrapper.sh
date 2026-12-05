#!/bin/sh
# douyin-open-cli v1.0.0（已移除自动静默更新）
# 本机为 aarch64，二进制为 x86-64，用 qemu 用户态模拟运行
exec qemu-x86_64-static -L /usr/x86_64-linux-gnu \
  "$HOME/.local/bin/douyin-open-cli.real" "$@"
