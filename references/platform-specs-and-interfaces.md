# 多平台接口接入与 12 平台规格参考（Interfaces & Platform Specs）

本文档用于帮助首次使用本 Skill 的创作者完成**自己的**分发接口（蚁小二 `yxer` CLI）与设计接口（Canva 可画）接入，并提供全网 11 大视频平台 + CSDN 配套文章平台的完整规格与 Schema 避坑速查表。本 Skill 采用三层物理隔离，不会包含、也不会读取任何他人的凭据。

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
2. 在客户端中绑定你自己的多平台账号（抖音、小红书、微信视频号、快手、哔哩哔哩、知乎、头条号、企鹅号、新浪微博、搜狐视频、百家号、CSDN 等）；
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
- `publish.defaultPlatforms`：你想默认一键同步的全部视频平台列表；
- `publish.companionArticlePlatforms`：你想可选以图文文章形式同步的平台（如 `["CSDN"]`）；
- `publish.xhsGroupName`：你在小红书创建的粉丝群名称（若无则留空 `""`）；
- `publish.xhsMinIntervalHours`：小红书相邻两篇笔记最小发布间隔小时数（默认 `24`，严防短间隔连发导致冷启动互搏与个位数曝光）；
- `publish.xhsCoolingOffUntil`：小红书违规后的 14 天纯净养权冷静期截止日期（格式 `YYYY-MM-DD`，未到期时自动跳过群聊挂载并强制零引流；平时留空 `""`）；
- `cover`：你的个人品牌边框色、文字色、高亮色与字体（默认 `Noto Sans SC` Black 900）。

---

## 四、 全网 12 平台规格与发布能力对照表

### A. 5 大核心主力视频平台

| 平台 | 单视频上限 | 封面比例 | 标题 / 描述上限 | 描述格式与自动换行要求 | 核心接口能力与必填项 | 关键避坑备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **抖音** | 8 GB | 竖版 3:4（`1080×1440`） | 标题 30 字 / 描述 1000 字 | **HTML 独立 `<p>` 分段**（分点用 `<p>1、...</p><p><br></p><p>2、...</p>`，防换行被折成空格） | `visibleType: 0` 公开、`allow_save: 0` 禁保存 | 原片 `<= 8 GB` 100% 无损直传；独立执行大白话强钩子与评论区/粉丝群承接，不受小红书严规限制 |
| **小红书** | 10 GB | 竖版 3:4（`1080×1440`） | **标题 20 字** / **必写 100 - 200 字独立正文（禁空白）** | **HTML 独立 `<p>` 分段**（每条分点独立 `<p>` + `<p><br></p>`） | `visibleType: 0`、`createType: 1` 原创、`group` 粉丝群（冷静期暂停） | **独立严审沙箱（不连累他端）**：封面/标题/话题/正文/置顶首评全链路禁硬引流与扣字领资料、禁竞品词（抖音等）、禁 `#AI副业`/`#AI变现`/`🛰️`；单日最多 1 条且间隔 `>= 24h` 独立错峰排期 |
| **微信视频号** | **2 GB** | 竖版 3:4（`<= 512 KB`） | 80 字 + 短标题 | **HTML 独立 `<p>` 分段**（严禁把 `1、2、3、4` 塞在同一 `<p>` 内） | `createType: 1` 原创、`pubType: 1` 直发 | 仅超 2 GB 时单独转码；封面上传必带 `--platform 视频号 --usage cover`；私域转化主阵地，可正常通过扩展链接/首评导流公众号 |
| **快手** | 10 GB | 竖版 3:4（`1080×1440`） | 常规标题 | **HTML 独立 `<p>` 分段**（每条分点独立 `<p>` + `<p><br></p>`） | `visibleType: 0`、`allow_download: false` 禁下载 | 话题必查 `yxer query topics` 精确匹配；新号首次需过安全验证 |
| **哔哩哔哩** | 8 GB（千粉 16 GB） | **横版 4:3（`1440×1080`）** | 标题 80 字 | **纯文本 `\n\n` 双换行**（每条分点独立成段空一行） | `category` 分区、`createType: 1` 自制原创、`1 - 10` 个 `tags` | 横版封面人脸需靠上摆放 |

### B. 6 大全网搜索 / 资讯 / 社媒同步视频平台

| 平台 | 单视频上限 | 封面比例 | 标题 / 描述上限 | 描述格式与自动换行要求 | 核心接口能力与必填项 | 关键避坑备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **知乎** | 4 GB | **横版 4:3** | 标题 `5 - 50` 字 / 描述 `1 - 500` 字 | **纯文本 `\n\n` 双换行** | 必填 `category`（查 `yxer query categories`）、`createType: 1` 原创、`pubType: 1` | 分类推荐选 `科技互联网` / `职场` 等垂直分类，吃透搜索与 AI 引用权重 |
| **头条号** | 16 GB | **横版 4:3** | **标题 `1 - 30` 字** / 描述 `1 - 400` 字 | **纯文本 `\n\n` 双换行** | 必填 `tags`（`1 - 5` 个）、`visibleType: 0`、`pubType: 1`、`declaration: 1`（自行拍摄） | `declaration` 选 `9/10` 需精选权益，普通号用 `1` 或 `0` |
| **企鹅号** | 4 GB | **横版 4:3** | 标题常规 / **描述严格 `<= 300` 字** | **纯文本 `\n\n` 双换行** | 必填 `tags`（`1 - 10` 个）、必填级联 `category`（两级路径）、`pubType: 1` | **重大避坑**：腾讯后端强制校验摘要 0 到 300 字（超限报 `-50313`）；`createType: 1` 需开通 `video_original` 权益否则设 `0` |
| **新浪微博** | 2 GB（普通号） | 竖版 3:4 | 标题 `1 - 80` 字 / 描述 `1 - 2000` 字 | **纯文本 `\n\n` 双换行**（文末空行后加 `#话题#`） | 必填 **`createType: 0`（原创！）**；按 `location-privilege` 填 `statement` | **重大避坑**：微博 `createType: 0` 才是原创；`statement_required=true` 时必填 `{"type":"no_annotation"}` 等动态选项 ID |
| **搜狐视频** | 4 GB | **横版 4:3** | 标题必填 / 描述与 `tags` 可选 | **纯文本 `\n\n` 双换行** | `declaration: 0`、`pubType: 1` | Schema 简洁，标题精准包含搜索关键词即可 |
| **百家号** | 4 GB | **横版主封面 `cover` + 竖版 `verticalCover`** | 标题 `1 - 30` 字 / **描述 `1 - 100` 字** | **纯文本 `\n` 逐条换行** | 必填 `description`、`pubType: 1`；支持 `tags`（`1 - 6` 个） | **重大避坑**：描述严格 `<= 100` 字；主封面 `cover` 上限 5 MB，可同时传入 `verticalCover` 双端适配；普通号省略 `first_exclusive_publish_v2` |

### C. 配套技术文章平台（仅支持 `article` 模式）

| 平台 | 支持类型 | 封面比例 | 标题 / 正文要求 | 核心接口能力与必填项 | 关键避坑备注 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CSDN** | **仅 `article` 文章**（不支持 `video`） | **横版 4:3**（`covers` 数组） | 标题 `5 - 100` 字 / HTML `content` + `desc` 摘要 | 必填 `tags`、`createType: 1` 原创、`pubType: 1` | 可将口播逐字稿精修为结构化 HTML 技术/商业文章同步发布，吃透开发者与搜索流量 |

---

## 五、 隐私安全自检清单（开源发布前必查）

每次向 GitHub 推送更新前，必须运行敏感信息扫描，确认以下内容在公开仓库中 **0 命中**：
- 无真实个人姓名 / 私人昵称 / 粉丝群名；
- 无 `/Users/<username>` 或 `C:\Users\<username>` 等本机绝对路径；
- 无任何 `apiKey`、`clientId`、`platformAccountId`、私有 UUID 或 Token；
- `config.local.json` 未被 `git add` 追踪。
