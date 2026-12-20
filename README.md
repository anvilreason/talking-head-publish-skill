# 口播封面制作与多平台分发 Skill（Talking-Head Publish Skill）

> **补齐 AI 口播工业化流水线的最后一块拼图：从双画幅成片到全网 12 大视频平台（YouTube 与抖音并列第一优先级）+ CSDN 配套技术文章高画质上线，专属封面、双画幅硬路由、爆款标题、扶持标签、发布设置全自动闭环。**
>
> 一套经过一线真实多平台发片打磨的 Agent Skill——覆盖 **YouTube + B 站专属 16:9 宽屏封面与常规 3:4 竖版 / 4:3 横版封面自动渲染（含百家号横竖双封面）**、**双画幅视频硬路由（16:9 专发 YouTube + B 站，4:5 发其余 10 平台）**、**Canva（可画）可选同步**、**12 大视频平台 + CSDN 实时上升热点、SEO 关键词与官方流量扶持标签独立调研**、**真 4K 分平台无损画质保护**，以及基于 **蚁小二 `yxer` CLI** 的本地客户端安全校验发布闭环。

![Version](https://img.shields.io/badge/version-v2.9.0-black)
![License](https://img.shields.io/badge/license-MIT-blue)
![Format](https://img.shields.io/badge/format-Agent%20Skill%20(SKILL.md)-green)

---

## 为什么需要这个 Skill？

大多数创作者剪完一条口播视频后，还要花 40 分钟在 5 个平台之间反复切后台，而且特别容易踩 4 个隐形坑：
1. **封面主页显小显细**：电脑大图看着还行，缩进抖音/小红书主页三列小图里字细得看不清；或者 B 站直接拿竖版封面裁切导致半张脸被切掉。
2. **5 平台硬贴同一段标题与标签**：用泛鸡汤标签把垂直科技/商业/知识账号打散，错过抖音/小红书/快手各平台的官方流量扶持池；描述词挤成一坨在手机上根本不想读。
3. **为了迁就一个平台，把全平台画质一刀切压糊**：因为微信视频号限制 2 GB，就把原本能直传 8 GB - 10 GB 的抖音、小红书、快手、B 站也压成低码率，叠加平台二压后糊成一片。
4. **隐私与凭据安全隐患**：网上很多自动化脚本把 API Key、账号 ID 写死在提示词或代码里，既难复用又不安全。

**`talking-head-publish-skill` 把「封面视觉工程 + 5 平台算法调研 + 分平台无损画质红线 + 严格安全发布门禁」全部沉淀成可复用、零凭据泄露的三层隔离 Skill。**

---

## 核心能力一览

| 模块 | 你能直接拿走什么标准 |
| :--- | :--- |
| **1. 高 CTR 三规格封面自动渲染与顶部/底部安全区红线（v2.7.0）** | 内置 `scripts/render_cover.py`（Chrome Headless + SVG），一键生成 **专属 `16:9` 宽屏封面（`1920×1080`，YouTube + 哔哩哔哩，`<= 2 MB`）**、**常规竖版 `3:4`（`1080×1440`）** 与 **常规横版 `4:3`（`1440×1080`）**；**强制锁定顶部/底部留空安全区**（`3:4` 上下各留 **`16%`** 彻底避开主页 `置顶` 角标与 `▷ 播放量` 撞字，`4:3` 上 `10%` / 下 `12%`，`16:9` 上 `10%` / 下 `13%` + 左右 `>= 260px`），支持 `--debug-safe-zone` 可视化验收；锁定 `Noto Sans SC` 极粗 `1:1` 正方形字形与 19px 描边 |
| **2. 双画幅视频硬路由 + 13 平台爆款标题与实时标签** | **强制双画幅硬路由（上传前 `ffprobe` 验真）**：**`16:9` 横屏原片/成片专发 YouTube 与哔哩哔哩**，**`4:5` 竖屏成片发其他全部 10 个视频平台**，严禁混发；**YouTube 与抖音并列第一优先级**，内置三轨爆款标题公式 + **全矩阵 12 平台实时 `yxer` 官方扶持池/SEO 热搜标签 SOP**；**严禁正文空白**（小红书必写 100 - 200 字独立正文）+ **描述词遇 `1、2、3、4` 强制自动换行防折叠**（HTML 独立 `<p>` + `<p><br></p>`，纯文本 `\n\n`）；CSDN 支持口播稿精修文章同步 |
| **3. 真 4K 分平台无损直传** | **绝不一刀切降画质**：YouTube（256 GB，16:9 4K）、哔哩哔哩（8/16 GB，16:9 4K）、抖音（8 GB，4:5 4K）、小红书/快手（10 GB）、头条号（16 GB）、知乎/企鹅号/百家号/搜狐视频（4 GB）上限内 100% 原始高清直传；仅超 2 GB 时才为微信视频号/新浪微博普通号单独转码，绝不连累其他平台 |
| **4. 全链路分平台物理隔离、小红书独立沙箱与安全门禁** | **绝不拿最严平台限制一刀切拖累其他平台**：封面、标题、话题、正文、置顶首评、CTA 引流与发布频率全部按平台独立决策——小红书独立执行严审沙箱（封面/标题/话题/正文/首评零硬引流与扣字领资料、禁竞品词/`#AI副业`/`#AI变现`/`🛰️`、必要时单独出安全封面、14 天冷静期暂停群挂载、`>= 24h` 单日最多 1 条）；抖音/视频号（挂公众号）/B 站/知乎/CSDN（放 GitHub）各自放开合法承接；外加素材零外链 URL 兜底自检与蚁小二 `yxer` CLI 审阅门禁 |
| **5. 多账号内容类型物理隔离与 AI 图文专号分发（v2.9.0）** | 支持同平台多账号严格分流（`videoPlatformAccountOverrides` + `imageOnlyAccounts`）：视频任务严禁触碰图文专号；AI 写真图文专号按小红书真人实拍网感标题 + 出图参数/服装场景光线约束正文 + 调性契合实时标签 + `declaration: 2` + 原生 `scheduledTime` 每日定时排期分发 |
| **6. 三层隐私安全隔离** | 公开仓库 0 账号、0 路径、0 API Key；个人偏好放 `.gitignore` 忽略的 `config.local.json`；蚁小二 API Key 独立保存在 `$HOME/.yxer/config.json`，Canva 授权由宿主 OAuth 独立托管 |

---

## 3 分钟接入你自己的账号开始用

> **隐私说明**：本仓库不包含任何作者的 API Key、账号或私人配置。你需要接入**你自己的**蚁小二 CLI（及可选 Canva）后即可全自动运行。

### 第 1 步：安装本 Skill 到你的 Agent Skills 目录

```bash
# Antigravity
git clone https://github.com/anvilreason/talking-head-publish-skill.git ~/.gemini/config/skills/talking-head-publish

# 或 Claude Code / Codex / Cursor
git clone https://github.com/anvilreason/talking-head-publish-skill.git ~/.claude/skills/talking-head-publish
```

### 第 2 步：创建你的本地私有配置文件（不会被 Git 提交）

```bash
cd ~/.gemini/config/skills/talking-head-publish
cp config.example.json config.local.json
```

打开 `config.local.json`，填入你自己的：
- `creatorNiche`（你的账号垂类定位，例如 `AI 商业科技博主` / `跨境电商实战`）
- `downloadsDir`（你的本地视频目录）
- `publish.xhsGroupName`（你的小红书粉丝群名称，没有可留空）
- `cover`（你的专属边框颜色、字体与配色）

### 第 3 步：接入你自己的蚁小二 `yxer` CLI（与可选 Canva）

```bash
# 1. 全局安装蚁小二官方 CLI 并同步底层技能
npm install -g @yixiaoermail/cli@latest
yxer skill sync --global

# 2. 在蚁小二桌面客户端获取你自己的 API Key 与 clientId 并写入本机配置
yxer config init --api-key "<你的_API_KEY>" --local-client-id "<你的_CLIENT_ID>"

# 3. 检查连通性与你的在线账号
yxer doctor
yxer accounts list --status 1 --json
```

*(可选：如需同步封面到 Canva 可画，在你的 Agent 插件市场登录你自己的 Canva 账号即可。详细接入说明见 [`references/platform-specs-and-interfaces.md`](./references/platform-specs-and-interfaces.md)。)*

### 第 4 步：开始分发

把剪好的视频和人像图放进你的目录，对 Agent 说：
> **“按 `talking-head-publish` Skill 帮我做封面并执行项目分发”**

Agent 会自动渲染封面给你预览确认 → 联网调研 5 平台上升热点与扶持标签 → 严格校验预演 → 获得你确认后一键提交到全部平台并追踪回执。

---

## 仓库目录结构

```text
talking-head-publish-skill/
├── SKILL.md                                  # 核心 Skill 执行指令
├── config.example.json                       # 个人偏好配置模板（复制为 config.local.json 使用）
├── scripts/
│   └── render_cover.py                       # 参数化 16:9 宽屏 / 3:4 竖版 / 4:3 横版高清封面渲染脚本
├── references/
│   └── platform-specs-and-interfaces.md      # 蚁小二 CLI / Canva 接口接入与 13 平台双画幅路由规格表
├── .gitignore                                # 强拦截本地私有配置与密钥文件
├── CHANGELOG.md                              # 版本迭代日志
├── README.md                                 # 使用说明
└── LICENSE                                   # MIT 开源协议
```

---

## 配套全链路口播开源三件套

- **写稿**：[talking-head-script-skill](https://github.com/anvilreason/talking-head-script-skill) — 口播文案撰写 Skill
- **精剪**：[talking-head-cut-skill](https://github.com/anvilreason/talking-head-cut-skill) — ChatCut 口播精剪与动效 Skill
- **分发**：**talking-head-publish-skill**（本仓库）— 封面自动制作与多平台自动化分发 Skill
- **桌面自动化**：[ReaDive](https://github.com/anvilreason/ReaDive) — 跨平台开源语音与视觉控电脑 AI 助手（国内免翻墙版 + 原生 MCP Server）

---

## 加入交流 · 孙睿彤 AI 创业俱乐部（2026 - 2027）

> 一个人闷头摸索很慢，一群实践者每天交流才走得更远。  
> 使用本 Skill 做封面/多平台分发遇到问题，或想高频交流 **AI 与自媒体 / AI 内容生产 / Codex · Claude · Gemini 实战 / 一人公司与 AI OPC**，欢迎扫码添加微信（备注 **「俱乐部」** 咨询入群）：

<p align="center">
  <img src="./assets/ai-club-poster.jpg" alt="孙睿彤 AI 创业俱乐部 2026-2027 扫码加微信" width="460" />
</p>

---

## License

MIT License — 欢迎自由复制、修改并在你的内容工作流中使用。如果对你有帮助，欢迎点一个 Star。
