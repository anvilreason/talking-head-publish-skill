# 多平台接口接入与 13 平台规格参考（Interfaces & Platform Specs）

本文档用于帮助首次使用本 Skill 的创作者完成**自己的**分发接口（蚁小二 `yxer` CLI）与设计接口（Canva 可画）接入，并提供全网 **12 大视频平台（YouTube 与抖音并列第一优先级）+ CSDN 配套文章平台** 的双画幅视频路由、专属封面规格与 Schema 避坑速查表。本 Skill 采用三层物理隔离，不会包含、也不会读取任何他人的凭据。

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
2. 在客户端中绑定你自己的多平台账号（抖音、Youtube、小红书、微信视频号、快手、哔哩哔哩、知乎、头条号、企鹅号、新浪微博、搜狐视频、百家号、CSDN 等）；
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
- **云发布（`--publish-channel cloud`）**：由蚁小二云端代理执行，适合电脑不在线场景，但依赖账号云端代理稳定性（注：YouTube 等海外账号按实际 `yxer validate` 支持的通道提交）。

---

## 二、 接入你自己的「Canva（可画）」封面同步接口（可选）

封面默认直接由内置 `scripts/render_cover.py` + 本机 Chrome Headless 渲染为高清封面（支持 `--mode widescreen` 16:9 / `--mode vertical` 3:4 / `--mode horizontal` 4:3），无需 Canva Pro 即可 100% 使用。如需同步到 Canva 素材库：

- **方式 A（Antigravity / 支持 MCP 的 Agent）**：在插件市场启用官方 **Canva** 插件，点击卡片完成你自己的 Canva OAuth 登录；
- **方式 B（命令行）**：安装 `@canva/cli` 并运行 `canva login` 授权你自己的 Canva 账号。

---

## 三、 创建你的本地私有配置 `config.local.json`

```bash
cp config.example.json config.local.json
```

打开 `config.local.json`，按你的实际信息修改（此文件已被 `.gitignore` 忽略，永远不会被提交到 Git）：
- `creatorNiche`：你的核心博主垂类（决定平台标签与 YouTube SEO 调研方向，防止账号标签跑偏）；
- `downloadsDir`：你日常导出双画幅成片的本地目录；
- `coverArchiveDir`：封面归档保存目录；
- `publish.tier1PriorityPlatforms`：第一优先级核心平台（默认 `["抖音", "Youtube"]`）；
- `publish.defaultPlatforms`：你想默认一键同步的全部 12 个视频平台列表；
- `publish.videoAspectRouting`：双画幅硬路由映射——`"16:9": ["Youtube", "哔哩哔哩"]`，`"4:5": ["抖音", "小红书", "视频号", "快手", "知乎", "头条号", "企鹅号", "新浪微博", "搜狐视频", "百家号"]`；
- `publish.youtubeCategory`：YouTube 视频分类 ID（科技/AI 商业博主默认 `"28"` Science & Technology，教育 `"27"`，默认人物博客 `"22"`）；
- `publish.companionArticlePlatforms`：可选以图文文章形式同步的平台（如 `["CSDN"]`）；
- `publish.xhsGroupName` / `xhsMinIntervalHours` / `xhsCoolingOffUntil`：小红书独立风控配置；
- `cover`：个人品牌配色、字体、居中保头顶默认裁切位（`faceYVertical: "24%"`、`faceYHorizontal: "22%"`、`faceYWidescreen: "22%"`）与 `widescreenMaxKb`（默认 `1950` KB，确保 YouTube 2 MB 缩略图红线 0 报错）。

---

## 四、 全网 13 平台双画幅路由、封面规格与发布能力对照表（v2.10.0）

> **封面构图、底图与精确边距硬标（v2.10.0）**：三规格统一要求**强档美颜校色 + 双目睁开表情自然 + 人物严格水平居中 + 露上半身 + 头顶留一拳（机位过近自动跨期借图）+ 严禁标题区背景虚化**；`3:4` 竖版上标题距顶蓝框 **`36px`（字顶 `4.7%`）**、下标题底沿 **`12.85%`（`160px`，避播放量角标）** 并通过 `getBBox()` 动态撑满宽；`16:9` 宽屏**上下标题水平居中且距上下蓝框统一 `36px`**（左右留 `>= 260px`）；`4:3` 横版顶 `>= 10%` / 底 `>= 12%`。封面审核与标题/描述审核执行**双锁独立阻断门禁**。`render_cover.py` 支持 `--debug-safe-zone` 输出红虚线参考线验证图。

### A. 6 大核心主力视频平台（抖音与 YouTube 并列 Tier 1 第一优先级）

| 平台 | 绑定视频画幅 | 单视频上限 | 封面比例与规格 | 标题 / 描述上限 | 描述格式与自动换行要求 | 核心接口能力与必填项 | 关键避坑备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **抖音（Tier 1）** | **`4:5` 竖屏** | 8 GB | 常规竖版 `3:4`（`1080×1440`） | 标题 30 字 / 描述 1000 字 | **HTML 独立 `<p>` 分段**（`<p>1、...</p><p><br></p><p>2、...</p>`） | `visibleType: 0` 公开、`allow_save: 0` 禁保存 | 原片 `<= 8 GB` 100% 无损直传；严选 `raw.tag == 1` 官方扶持池；独立执行大白话强钩子，不受小红书严规限制 |
| **YouTube（Tier 1）** | **`16:9` 横屏** | **256 GB** | **专属 `16:9` 宽屏（`1920×1080`, `<= 2 MB`）** | 标题 100 字符（推荐 `45 - 65` 字符防截断）/ 描述 5000 字符 | **纯文本 `\n\n` 双换行**（前 2 行强钩子 + 分点 + 可选 `00:00` 章节时间轴 + 延伸链接 + 3-5 `#Hashtag`） | `yxer` 平台名 **`Youtube`**；`formType: "task"`、`category: "28"`（科技）、`visible: "public"`、`license: "youtube"`、`embeddable: true`、`madeForKids: false`、`containsSyntheticMedia: false`、`tags` 中英 SEO 关键词数组 | **与抖音同级最高优先级**；100% 真 4K `3840×2160` 无损直传；封面避开右下角时长角标且严守 `<= 2 MB`（需手机已验证 YouTube 账号）；完全不受小红书禁外链限制，可放 GitHub/延伸链接与完整技术术语 |
| **小红书** | **`4:5` 竖屏** | 10 GB | 常规竖版 `3:4`（`1080×1440`） | **标题 20 字** / **必写 100 - 200 字独立正文（禁空白）** | **HTML 独立 `<p>` 分段**（每条分点独立 `<p>` + `<p><br></p>`） | `visibleType: 0`、`createType: 1` 原创、`group` 粉丝群（冷静期暂停） | **独立严审沙箱（绝不连累他端）**：封面/标题/话题/正文/置顶首评零硬引流与扣字领资料、禁竞品词（抖音等）、禁 `#AI副业`/`#AI变现`/`🛰️`；单日最多 1 条且间隔 `>= 24h` |
| **微信视频号** | **`4:5` 竖屏** | **2 GB** | 常规竖版 `3:4`（`<= 512 KB`） | 80 字 + 短标题 `<= 16` 字 | **HTML 独立 `<p>` 分段**（严禁把 `1、2、3、4` 塞在同一 `<p>` 内） | `createType: 1` 原创、`pubType: 1` 直发 | 仅超 2 GB 时单独转码；封面上传必带 `--platform 视频号 --usage cover`；私域转化主阵地，可正常导流公众号 |
| **快手** | **`4:5` 竖屏** | 10 GB | 常规竖版 `3:4`（`1080×1440`） | 常规标题 | **HTML 独立 `<p>` 分段**（每条分点独立 `<p>` + `<p><br></p>`） | `visibleType: 0`、`allow_download: false` 禁下载 | 话题必查 `yxer query topics` 精确匹配官方活动池 |
| **哔哩哔哩** | **`16:9` 横屏** | 8 GB（千粉 16 GB） | **专属 `16:9` 宽屏（`1920×1080`, `<= 5 MB`）** | 标题 80 字 | **纯文本 `\n\n` 双换行**（每条分点独立成段空一行） | `category` 分区、`createType: 1` 自制原创、`participationTopic` 官方激励活动、`1 - 10` 个 `tags` | 与 YouTube 共享 **`16:9` 真 4K 原片 + 专属 `16:9` 宽屏封面**（左右留白避开 PC 16:10 裁切与右下角时长角标）；可放时间轴与开源链接 |

### B. 6 大全网搜索 / 资讯 / 社媒同步视频平台（统一使用 `4:5` 竖屏成片 + 常规封面）

| 平台 | 绑定视频画幅 | 单视频上限 | 封面比例 | 标题 / 描述上限 | 描述格式与自动换行要求 | 核心接口能力与必填项 | 关键避坑备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **知乎** | `4:5` 竖屏 | 4 GB | 常规横版 `4:3` | 标题 `5 - 50` 字 / 描述 `1 - 500` 字 | **纯文本 `\n\n` 双换行** | 必填 `category`（查 `yxer query categories`）、`createType: 1` 原创、`pubType: 1` | 分类推荐选 `科技互联网`，正常可放开源/深度延伸资料 |
| **头条号** | `4:5` 竖屏 | 16 GB | 常规横版 `4:3` | **标题 `1 - 30` 字** / 描述 `1 - 400` 字 | **纯文本 `\n\n` 双换行** | 必填 `tags`（`1 - 5` 个）、`visibleType: 0`、`pubType: 1`、`declaration: 1`（自行拍摄） | `declaration` 普通号用 `1` 或 `0` |
| **企鹅号** | `4:5` 竖屏 | 4 GB | 常规横版 `4:3` | 标题常规 / **描述严格 `<= 300` 字** | **纯文本 `\n\n` 双换行** | 必填 `tags`（`1 - 10` 个）、必填两级级联 `category`、`pubType: 1` | **重大避坑**：摘要超 300 字报 `-50313`；`createType: 1` 需开通 `video_original` 权益 |
| **新浪微博** | `4:5` 竖屏 | 2 GB（普通号） | 常规竖版 `3:4` | 标题 `1 - 80` 字 / 描述 `1 - 2000` 字 | **纯文本 `\n\n` 双换行**（文末空行后加 `#话题#`） | 必填 **`createType: 0`（原创！）**；按 `location-privilege` 填 `statement` | **重大避坑**：微博 `createType: 0` 才是原创 |
| **搜狐视频** | `4:5` 竖屏 | 4 GB | 常规横版 `4:3` | 标题必填 / 描述与 `tags` 可选 | **纯文本 `\n\n` 双换行** | `declaration: 0`、`pubType: 1` | 标题精准包含科技搜索关键词 |
| **百家号** | `4:5` 竖屏 | 4 GB | **常规横版 `4:3` `cover` + 竖版 `3:4` `verticalCover`** | 标题 `1 - 30` 字 / **描述 `1 - 100` 字** | **纯文本 `\n` 逐条换行** | 必填 `description`、`pubType: 1`、`tags`（`1 - 6` 个） | 描述严格 `<= 100` 字；主封面 `cover` 上限 5 MB |

### C. 配套技术文章平台（仅支持 `article` 模式）

| 平台 | 支持类型 | 封面比例 | 标题 / 正文要求 | 核心接口能力与必填项 | 关键避坑备注 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CSDN** | **仅 `article` 文章**（不支持 `video`） | 常规横版 `4:3`（`covers` 数组） | 标题 `5 - 100` 字 / HTML `content` + `desc` 摘要 | 必填 `tags`、`createType: 1` 原创、`pubType: 1` | 将口播逐字稿精修为结构化 HTML 技术/商业文章同步发布，可正常放 GitHub 链接 |

---

## 五、 YouTube 常用分类 ID 速查（`yxer` `contentPublishForm.category`）

| Category ID | 英文官方分类 | 中文对应 | 适用建议 |
| :--- | :--- | :--- | :--- |
| **`"28"`** | **Science & Technology** | **科学与技术** | **AI / 商业科技 / 效率工具 / 评测口播首选推荐** |
| **`"27"`** | **Education** | **教育** | 深度方法论、实操教程、认知拆解类视频适用 |
| `"22"` | People & Blogs | 人物与博客 | `yxer` 默认值；个人日常/Vlog 适用 |
| `"25"` | News & Politics | 新闻与政治 | 纯行业新闻快讯适用 |

---

## 六、 隐私安全自检清单（开源发布前必查）

每次向 GitHub 推送更新前，必须运行敏感信息扫描，确认以下内容在公开仓库中 **0 命中**：
- 无真实个人姓名 / 私人昵称 / 粉丝群名；
- 无 `/Users/<username>` 或 `C:\Users\<username>` 等本机绝对路径；
- 无任何 `apiKey`、`clientId`、`platformAccountId`、私有 UUID 或 Token；
- `config.local.json` 未被 `git add` 追踪。
