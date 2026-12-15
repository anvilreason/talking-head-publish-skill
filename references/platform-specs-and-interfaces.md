# 多平台接口接入与平台规格参考（Interfaces & Platform Specs）

本文档用于帮助首次使用本 Skill 的创作者完成**自己的**分发接口（蚁小二 `yxer` CLI）与设计接口（Canva 可画）接入。本 Skill 采用三层物理隔离，不会包含、也不会读取任何他人的凭据。

---

## 一、 接入你自己的「蚁小二 `yxer` CLI」多平台分发接口

### 1. 安装 CLI 并同步官方底层技能
```bash
npm install -g @yixiaoermail/cli@latest
yxer --version
yxer skill sync --global
```

### 2. 获取你自己的 API Key 与本机 `clientId`
1. 前往蚁小二官网（https://www.yixiaoer.cn）下载并登录你的蚁小二桌面客户端；
2. 在客户端中绑定你自己的抖音、小红书、微信视频号、快手、哔哩哔哩账号；
3. 进入客户端的 **「蚁小二 CLI / 开放平台 API 密钥」** 管理页面，新建并复制属于你的 `API Key`；
4. 若希望走**本机客户端发布**（推荐：走你本机真实网络与登录态，风控最稳），顺手复制你的本机 `clientId`。

### 3. 写入本机私有凭据（仅保存在你电脑本地，绝不进 Git）
```bash
# 同时配置云发布 API Key 与本机客户端发布 clientId
yxer config init --api-key "<你的_API_KEY>" --local-client-id "<你的_CLIENT_ID>"

# 自检连通性与在线账号
yxer doctor
yxer accounts list --status 1 --json
```
- 凭据会自动加密/写入你本机用户目录 `$HOME/.yxer/config.json`（权限 `600`），与本 Skill 仓库完全隔离。

### 4. 本地客户端发布 vs 云发布选择建议
- **本地客户端发布（`--publish-channel local`，推荐）**：由你电脑上运行的蚁小二桌面端提交，走本机真实 IP 与登录环境，不易触发异地风控；客户端关闭时 Agent 可自动唤醒启动（macOS：`open -a "蚁小二4.0"`）。
- **云发布（`--publish-channel cloud`）**：由蚁小二云端代理执行，适合电脑不在线场景，但依赖账号云端代理稳定性。

---

## 二、 接入你自己的「Canva（可画）」封面同步接口（可选）

封面默认直接由内置 `scripts/render_cover.py` + 本机 Chrome Headless 渲染为高清无损 PNG，无需 Canva Pro 即可 100% 使用。如果你希望把生成的封面同步存档到自己的 Canva 素材库：

- **方式 A（Antigravity / 支持 MCP 的 Agent）**：在插件市场启用官方 **Canva** 插件，点击卡片完成你自己的 Canva OAuth 登录；
- **方式 B（命令行）**：安装 `@canva/cli` 并运行 `canva login` 授权你自己的 Canva 账号。

---

## 三、 创建你的本地私有配置 `config.local.json`

```bash
cp config.example.json config.local.json
```

打开 `config.local.json`，按你的实际信息修改（此文件已被 `.gitignore` 忽略，永远不会被提交到 Git）：
- `creatorNiche`：你的核心博主垂类（决定平台标签调研方向，防止账号标签跑偏）；
- `downloadsDir`：你日常导出成片的本地目录；
- `coverArchiveDir`：封面归档保存目录；
- `publish.xhsGroupName`：你在小红书创建的粉丝群名称（若无则留空 `""`）；
- `cover`：你的个人品牌边框色、文字色、高亮色与字体（默认 `Noto Sans SC` Black 900）。

---

## 四、 5 大平台规格与发布能力对照表

| 平台 | 单视频大小上限 | 封面比例 | 标题上限 | 核心接口能力 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **抖音** | 8 GB（网页/客户端） | 竖版 3:4（`1080×1440`） | 30 字 | `visibleType: 0` 公开、`allow_save: 0` 禁止保存 | 原片 <= 8 GB 100% 无损直传 |
| **小红书** | 10 GB（创作者平台） | 竖版 3:4（`1080×1440`） | **20 字** | `visibleType: 0`、`createType: 1` 原创、`group` 粉丝群 | 账号防保存建议在小红书 App「设置 → 通用设置」开启全局禁止 |
| **微信视频号** | **2 GB** | 竖版 3:4（`<= 512 KB`） | 80 字 + 短标题 | `createType: 1` 原创、`pubType: 1` 直发 | 仅超 2 GB 时单独转码；封面上传必带 `--platform 视频号 --usage cover` |
| **快手** | 10 GB | 竖版 3:4（`1080×1440`） | 常规标题 | `visibleType: 0`、`allow_download: false` 禁下载 | 话题必查 `yxer query topics` 精确匹配；新号首次发布需在创作者中心过一次安全验证 |
| **哔哩哔哩** | 8 GB（千粉 16 GB） | **横版 4:3（`1440×1080`）** | 80 字 | `category` 分区、`createType: 1` 自制原创、`1 - 10` 个 `tags` | 唯一使用横版封面的平台，人脸需靠上摆放 |

---

## 五、 隐私安全自检清单（开源发布前必查）

每次向 GitHub 推送更新前，必须运行敏感信息扫描，确认以下内容在公开仓库中 **0 命中**：
- 无真实个人姓名 / 私人昵称 / 粉丝群名；
- 无 `/Users/<username>` 或 `C:\Users\<username>` 等本机绝对路径；
- 无任何 `apiKey`、`clientId`、`platformAccountId`、私有 UUID 或 Token；
- `config.local.json` 未被 `git add` 追踪。
