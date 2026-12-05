# 抖音开放 CLI · 1.0.0 原版（去除自动更新）

本仓库是抖音开放 CLI **1.0.0 原版**，只做了一处改动：**移除自动静默更新**。其余功能与官方 1.0.0 完全一致，保留完整的 10 个命令组 / 47 条命令。

官方后续版本（1.0.12 起）会把 47 条命令砍到 9 条，`search`、`comment`、`history`、`avatar`、`high-code-avatar` 整组被删。本版本保留这些功能，并堵死自动更新，避免被静默替换成阉割版。

> 本文基于[官方安装指南](https://lf-aihub.douyinpic.com/obj/developer/douyin-open-cli/douyin-open-cli-installation-guide.md)改写。**唯一实质差异在「更新」一节**：官方会自动升级到新版，本版本不会。安装源也改为本仓库，否则官方脚本会拉到 1.0.12。

---

## 与官方版的差异（先看这个）

| 项目 | 官方 1.0.0 | 本仓库 |
| --- | --- | --- |
| 命令 | 47 条 | 47 条（一致） |
| 自动更新 | 每 24h 检测并后台替换 | **已移除** |
| `self update` | 可升级 | 无安装记录，不替换文件 |
| 安装源 | 官方 CDN（现为 1.0.12） | 本仓库（锁定 1.0.0） |
| Skill 文档 | 官方 9 份 | 官方 9 份（一致） |

去更新的实现方式：对 `internal/update.(*Client).Automatic` 打了 5 字节 jump，令每日检查直接返回「无更新」。原版二进制 SHA256 `c8931555…d0f01`，本版 `faae3bb4…a5a0`，除这 5 字节外逐字节一致。详见 `scripts/patch_no_update.py`。

---

## macOS / Linux 安装

**不要运行官方 `install.sh`**——它会去版本接口拉最新版（现在是 1.0.12），装到的就是阉割版。请直接从本仓库下载静态二进制：

```sh
mkdir -p ~/.local/bin ~/.agents/skills
curl -fL -o ~/.local/bin/douyin-open-cli \
  https://raw.githubusercontent.com/xqe-bkflda/douyin-open-cli-1.0.0-noautoupdate/main/bin/douyin-open-cli
chmod +x ~/.local/bin/douyin-open-cli
curl -fL -o /tmp/skills.tar.gz \
  https://github.com/xqe-bkflda/douyin-open-cli-1.0.0-noautoupdate/archive/refs/heads/main.tar.gz
tar -xzf /tmp/skills.tar.gz -C /tmp
cp -r /tmp/douyin-open-cli-1.0.0-noautoupdate-main/skills/douyin-open-cli ~/.agents/skills/
export PATH="$HOME/.local/bin:$PATH"
douyin-open-cli --version    # douyin-open-cli version 1.0.0
```

默认位置与官方一致：CLI 在 `~/.local/bin/douyin-open-cli`，Skill 在 `~/.agents/skills/douyin-open-cli/`。把 `export PATH` 那行加进 shell 配置可永久生效。

**aarch64 设备（如 Android proot）**：仓库里的 `bin/douyin-open-cli` 是 x86-64，需经 qemu 运行。用随附 wrapper：

```sh
cp bin/douyin-open-cli ~/.local/bin/douyin-open-cli.real
cp bin/douyin-open-cli-wrapper.sh ~/.local/bin/douyin-open-cli
chmod +x ~/.local/bin/douyin-open-cli ~/.local/bin/douyin-open-cli.real
```

> 平台覆盖：本地保留了全部 6 个平台原版包（darwin / linux / windows × amd64 / arm64），但本仓库目前只发布 **linux-amd64** 的 patch 版（唯一实测验证）。需要其他平台可以索取。

渠道安装（aihsx / kaka / zhendi / kpznx / syhcb）会给 OpenAPI 和 Passport 请求带上 `app_channel`/`channel`。本版本同样支持：安装后把渠道值写入配置目录 `douyin-open-cli/channel` 即可，或用 `DOUYIN_OPEN_CLI_CONFIG_DIR` 指定绝对配置目录。

## Windows 安装

官方 `install.ps1` 同样会拉最新版，不要直接用。手动安装本仓库的静态二进制：

```powershell
$base = "https://raw.githubusercontent.com/xqe-bkflda/douyin-open-cli-1.0.0-noautoupdate/main"
Invoke-WebRequest -UseBasicParsing "$base/bin/douyin-open-cli" -OutFile douyin-open-cli.exe
.\douyin-open-cli.exe --version
```

Skill 目录从本仓库 `skills/douyin-open-cli/` 取，放到 `%USERPROFILE%\.agents\skills\`。Windows 版二进制尚未在本仓库发布（见上方平台覆盖说明）。

---

## 扫码登录

```sh
douyin-open-cli auth login
```

用抖音扫描二维码并确认授权。已有有效且满足权限要求的登录状态会直接复用。根据返回的 `qr_image_path` 打开二维码；Agent 应直接展示该 PNG。登录会申请本版本的全部默认权限。

非阻塞流程：

```sh
douyin-open-cli auth login --begin
# 展示返回的 qr_image_path，用户确认后执行：
douyin-open-cli auth login --complete
```

若仍返回 `pending`，按 `retry_after_seconds` 等待后再次检查。

> 注意：在 aarch64 设备上，PC 设备 SDK 不支持 Linux arm64，扫码登录会返回 `AUTH_DEVICE_UNAVAILABLE`。业务命令（查询类）不受影响；需要登录时用 x86-64 + qemu 运行。

## 查看命令

```sh
douyin-open-cli -h
douyin-open-cli video -h
douyin-open-cli video list -h
douyin-open-cli video list --count 10
```

被官方新版砍掉、本版本保留的命令：

```sh
douyin-open-cli search all -h
douyin-open-cli comment list -h
douyin-open-cli history video -h
douyin-open-cli avatar create -h
douyin-open-cli high-code-avatar publish -h
```

按需读取 Skill 中的子命令参考。写入操作需要用户确认并传入 `--yes`；可先用 `--dry-run` 预览。

## 更新（本版本已移除）

官方版每 24 小时通过 `open.douyin.com` 检测并自动升级；`DOUYIN_OPEN_CLI_NO_UPDATE_CHECK` 已失效。**本版本已移除该行为**：

- 普通业务命令不再触发每日版本检查，不再后台下载或替换二进制 / Skill
- 不携带安装记录（`.douyin-open-cli-install`），`self update` 定位不到目标，不会替换文件
- `self update --check` 仅查询，不影响文件

如需升级，请手动重新下载并覆盖——但那会是阉割版，请确认你确实需要。

```sh
douyin-open-cli --version
douyin-open-cli self update --check    # 只查询，不安装
```

> 保持「不要创建 `.douyin-open-cli-install`」，这是防止被更新的第二道保险。

---

本仓库仅用于个人保留 1.0.0 完整功能、防止静默降级，与抖音开放平台无授权关系。
