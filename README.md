# douyin-open-cli 1.0.0 · 去自动更新版

抖音开放 CLI **1.0.0 原版**，只做了一处改动：**去掉自动静默更新**。其余功能与原版一致，保留全部 10 个命令组 / 47 条命令。

## 为什么有这个仓库

官方后续版本（1.0.12）把命令从 47 条砍到 9 条，`search`、`comment`、`history`、`avatar`、`high-code-avatar` 整组被删。官方版还会每 24 小时自动检查并后台替换成新版。

这个仓库锁定 1.0.0，保留被砍掉的功能，并移除自动更新检查——避免哪天醒来发现 CLI 被静默换成了阉割版。

原版与 1.0.12 的功能对照见 [版本对照](版本对照-1.0.0-vs-1.0.12.md)。

## 仓库里有什么

- `bin/` — 6 个平台的 patch 二进制（相对原版只改 3~5 字节）
- `skills/douyin-open-cli/` — 官方 9 份 Skill 文档（原样保留）
- `scripts/` — patch 脚本，可自行复现
- `AGENTS.md` — **给 AI 看的自动安装指令**，把本文件交给任意 AI，它会自行下载安装
- `版本对照-1.0.0-vs-1.0.12.md` — 被砍功能的完整清单

## 平台

| 平台 | 文件 |
| --- | --- |
| macOS Intel | `bin/douyin-open-cli-1.0.0-darwin-amd64` |
| macOS Apple Silicon | `bin/douyin-open-cli-1.0.0-darwin-arm64` |
| Linux x86-64 | `bin/douyin-open-cli-1.0.0-linux-amd64` |
| Linux arm64 | `bin/douyin-open-cli-1.0.0-linux-arm64` |
| Windows x64 | `bin/douyin-open-cli-1.0.0-windows-amd64.exe` |
| Windows arm64 | `bin/douyin-open-cli-1.0.0-windows-arm64.exe` |

每个二进制只把 `(*Client).Automatic` 的首次调用改成直接返回「无更新」，其余逐字节不变。patch 前后仅差 3~5 字节，见 `scripts/patch_all_platforms.py`。

## 安装

- **AI 自动安装**：把 [AGENTS.md](AGENTS.md) 放到项目根目录或发给任意 AI，按里面步骤执行。
- **手动安装**：见 [AGENTS.md](AGENTS.md) 的「手动等价命令」一节。

## 免责声明

本仓库仅供个人学习、研究与技术备份使用。

- 二进制原始文件来自抖音开放平台官方公开下载渠道，本仓库**未获抖音开放平台官方授权、背书或关联**，与字节跳动及抖音官方无任何隶属关系。
- 本仓库的修改仅为移除自动更新检查，未改动任何业务功能，也未注入任何额外代码。修改版二进制按「原样」提供，不保证其安全性、完整性或适用性。
- 使用者应自行判断并承担使用本软件的全部风险，包括但不限于账号状态、数据丢失或与第三方服务条款的冲突。
- 不得将本仓库用于任何违反法律法规或第三方服务条款的用途。若相关方要求停止分发，作者将配合下架。
- 商标、产品名称归各自权利人所有。
