# douyin-open-cli 1.0.0（原版 · 去除自动更新）

抖音开放 CLI **1.0.0 原版**，仅移除「自动静默更新」，其他功能与官方 1.0.0 完全一致。

官方后续版本会把 47 条命令砍到 9 条（search / comment / history / avatar / high-code-avatar 整组被删）。本仓库保留完整的 1.0.0，并堵死自动更新，防止被静默替换成阉割版。

## 这是什么

- 二进制：官方 `douyin-open-cli-1.0.0-linux-amd64` 原版，**只改了 1 处**（见下方「去除了什么」）
- Skill：官方 1.0.0 全套 9 份文档，原样保留
- 命令：10 个命令组 / 47 条命令，一个不少

## 去除了什么

对 `internal/update.(*Client).Automatic` 打了 1 个 jump patch：

```
地址  0x73c1ff  原文  nop + call Daily       （每 24h 检查并后台替换二进制）
      0x73c1ff  改为  jmp 0x73c8ec            （直接返回零值 Status + nil error）
```

效果：普通业务命令不再触发每日版本检查、不再后台下载/替换二进制和 Skill。

`self update` 显式调用仍然存在于代码里，但本发布**不含安装 receipt**（`.douyin-open-cli-install`），更新路径定位不到目标，因此不会替换任何文件。

原版二进制 SHA256：`c89315557c97ed55e34dd890916618dca8b3f9438ed7522ae53d75d5362d0f01`
本版二进制 SHA256：`faae3bb45b33d92db29165fe1be7f6d269757839a446caaad1984f4a665ac5a0`
（除上述 5 字节 jump 外，其余字节与原版逐字节一致）

## 安装

在 aarch64 设备（如 Android proot）上，用随附 wrapper 经 qemu 运行：

```sh
mkdir -p ~/.local/bin ~/.agents/skills
cp bin/douyin-open-cli ~/.local/bin/douyin-open-cli.real
cp bin/douyin-open-cli-wrapper.sh ~/.local/bin/douyin-open-cli
chmod +x ~/.local/bin/douyin-open-cli ~/.local/bin/douyin-open-cli.real
cp -r skills/douyin-open-cli ~/.agents/skills/
export PATH="$HOME/.local/bin:$PATH"
douyin-open-cli --version    # douyin-open-cli version 1.0.0
```

原生 x86-64 机器可直接用 `bin/douyin-open-cli`，无需 wrapper。

**不要**创建 `.douyin-open-cli-install` receipt —— 这是防止被更新的第二道保险。

## 验证

```sh
douyin-open-cli --help                 # 10 个命令组
douyin-open-cli search all --help      # 被砍的命令仍在
douyin-open-cli comment list --help
douyin-open-cli history video --help
douyin-open-cli avatar create --help
douyin-open-cli high-code-avatar publish --help
```

## 复现 patch

见 `scripts/patch_no_update.py`（硬编码了本地路径，按自己的环境改 `SRC` / `DST` 即可）。

## 说明

本仓库仅用于个人保留 1.0.0 完整功能与防止静默降级，无任何第三方授权关系。
