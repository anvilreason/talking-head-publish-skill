---
name: talking-head-publish
version: 2.0.0
description: "口播视频封面自动制作与全网 11 大视频平台（抖音、小红书、微信视频号、快手、哔哩哔哩、知乎、头条号、企鹅号、新浪微博、搜狐视频、百家号）+ CSDN 配套技术文章自动化分发 Skill。涵盖高点击率 3:4 竖版与 4:3 横版封面渲染、Canva 可画同步、分平台实时上升热点与官方流量扶持标签调研、分点空行描述排版、4K 60fps 分平台无损直传，以及基于蚁小二 yxer CLI 的本机/云端安全校验发布闭环。"
---

# 口播封面制作与多平台自动化分发 Skill（v2.0.0）

> 适用场景：用户要求制作口播视频封面、把剪好的视频一键分发到 **全网 11 大视频平台（抖音、小红书、微信视频号、快手、哔哩哔哩、知乎、头条号、企鹅号、新浪微博、搜狐视频、百家号）** 及可选同步配套文章至 **CSDN**，或触发「项目分发 / 多平台分发 / 一键发视频」任务时自动激活。
>
> **隐私与安全红线**：本 Skill 为三层隔离架构——本文件与脚本只包含通用方法论与执行引擎，**严禁在 Skill、脚本或 Git 仓库中硬编码任何 API Key、账号 ID、个人隐私路径或密码**。用户个人偏好存放在本地 `config.local.json`（被 `.gitignore` 忽略），平台凭据由 `$HOME/.yxer/config.json` 与宿主 Canva OAuth 独立托管。

---

## 一、 启动前置检查（配置与接口自检）

每次执行分发任务，按顺序完成以下 3 项检查：

1. **加载本地偏好配置**：
   - 检查本 Skill 目录下是否存在 `config.local.json`；若存在则读取其中的 `creatorNiche`、`downloadsDir`、`coverArchiveDir`、`publish` 与 `cover` 配置。
   - 若不存在（首次使用），引导用户复制 `config.example.json` 为 `config.local.json` 并填写自己的博主垂类、常用目录、目标平台矩阵与封面配色，或按对话中用户指定参数执行。
2. **检查分发接口（蚁小二 `yxer` CLI）**：
   - 运行 `yxer doctor` 与 `yxer accounts list --status 1 --json` 检查连通性与在线账号。
   - 若本机尚未安装 `yxer` 或提示缺少 `apiKey`，立即暂停发布并按 [`./references/platform-specs-and-interfaces.md`](./references/platform-specs-and-interfaces.md) 引导用户完成自身账号的 CLI 安装与 `yxer config init --api-key <你的Key>` 初始化（绝不复用或假设他人凭据）。
   - **默认覆盖当前已授权的全部在线视频平台**（`publish.defaultPlatforms` 与 `yxer accounts list --status 1` 取交集，当前全矩阵为 11 大视频平台）；对于 `publish.companionArticlePlatforms`（如 **CSDN**，蚁小二 CLI 仅支持 `article` 文章发布、不支持 `video`），自动识别为配套图文文章通道，不强行调用 `video` 通道。
   - 若 `publish.channel == "local"`（本地客户端发布），检查本机客户端是否正在运行；未运行时自动执行 `open -a "<desktopAppName>"`（macOS，如 `蚁小二4.0`）唤醒客户端并等待连上线，**绝不擅自静默改走云发布**。
3. **可选检查 Canva（可画）接口**：
   - 若 `publish.canvaSync == true` 或用户要求同步可画，检查宿主是否已登录 Canva 插件/CLI；未登录时提示用户完成自己的 Canva OAuth 授权，不绕过授权。

---

## 二、 Step 1：素材扫描与高点击率封面制作

1. **自动定位本地素材**：
   - 若用户未给完整文件路径，优先扫描 `downloadsDir`（如本地「下载」目录）与当前项目成片目录，列出最新视频成片与人像素材供确认，同时读取对应口播稿/逐字稿以提炼封面与文案核心卖点。
2. **分平台封面尺寸铁律（12 平台全矩阵适配）**：
   - **竖版 3:4 封面（`1080 × 1440`）**：**抖音、小红书、微信视频号、快手、新浪微博**（只上传竖版封面，不填横版封面字段）；
   - **横版 4:3 封面（`1440 × 1080`）**：**哔哩哔哩（B 站）、知乎、头条号、企鹅号、搜狐视频、CSDN（文章封面）**（在 PC 端及信息流横卡中完整不裁脸）；
   - **横 + 竖双封面同时传入**：**百家号**（主封面 `cover` 传横版 4:3，竖版 `verticalCover` 传竖版 3:4，横竖双端信息流自动最佳适配）。
3. **固定视觉规范（高 CTR 主页三列小图实测标准）**：
   - **模板结构**：圆角边框（默认浅蓝 `#67BBFB`）+ 中间高清真人人像 + 上下**黑边黄色极粗大字**（核心冲突词用红字 `#FF2620` 黑边高亮）。
   - **字体与正方形字形铁律**：
     - 标题字体锁定 **`Noto Sans SC`**（本地 `Noto Sans CJK SC Black`，weight `900`）；
     - **严格保持自然 `1:1` 正方形字形比例（`scale(1, 1)`，严禁纵向拉高或横向压扁）** + 利落黑色描边（`stroke-width: 19`）+ 轻投影；
     - 字号尽量占满上下区域约 **90% - 94%** 宽度，确保缩进手机主页三列缩略图时依然粗壮醒目。
   - **排版与构图铁律**：
     - 竖版 3:4：上字居中、下字居中，人像居中不遮挡脸部；
     - 横版 4:3：**人脸必须靠上摆放**（头顶贴近上边缘、面部位于中上部，下巴下方留足空白给右下角大字），上字左上对齐、下字右下对齐。
4. **调用内置脚本渲染并肉眼验收**：
   ```bash
   # 竖版 3:4（抖音 / 小红书 / 视频号 / 快手 / 新浪微博 / 百家号竖版）
   python3 scripts/render_cover.py \
     --image "<人像原图路径>" \
     --top "<上行大字>" \
     --bottom "<下行大字>" \
     --highlight "<可选红字高亮词>" \
     --mode vertical \
     --config config.local.json \
     --output "<输出竖版PNG路径>"

   # 横版 4:3（B 站 / 知乎 / 头条号 / 企鹅号 / 搜狐视频 / 百家号主封面 / CSDN）
   python3 scripts/render_cover.py \
     --image "<人像原图路径>" \
     --top "<上行大字>" \
     --bottom "<下行大字>" \
     --highlight "<可选红字高亮词>" \
     --mode horizontal \
     --config config.local.json \
     --output "<输出横版PNG路径>"
   ```
   - 渲染完成后必须逐张肉眼检查成图（无遮脸、无折行、无字形拉伸）；若启用 Canva 同步，将成图上传至用户 Canva 素材库；**必须先将封面成图展示给用户确认，确认通过后才进入上传与分发环节**。

---

## 三、 Step 2：分平台深度调研爆款标题、排版与上升扶持标签

**严禁全平台照搬同一套标题与标签！** 每次分发前必须执行以下 3 项动作：

1. **死锚账号垂直定位（`creatorNiche`）**：
   - 所有话题标签必须坚定服务于用户的核心博主垂类（如「AI 商业科技」「效率工具」「垂直行业实战」），**严禁为了凑热点把标签打散成泛鸡汤/泛情感标签**，确保平台算法持续精准识别账号垂类。
2. **分 11 视频平台 + CSDN 文章逐一适配（联网热点 + 平台真实接口查询）**：
   - **5 大核心主战场（独立深度调研上升热点 + 官方流量扶持活动标签）**：
     - **抖音**：标题 `1 - 30` 字（前几字强钩子）+ 描述 `1000` 字内嵌入官方扶持标签 + 垂直上升 `#话题`；
     - **小红书**：标题严格 **`20` 字以内**（强搜索词 + 干货/痛点）+ 正文 `1000` 字内 + 官方视频激励与垂直高搜索 `#话题`；
     - **微信视频号**：标题 `80` 字内 / 短标题 + 适合朋友圈与微信群转发的深度商业科技描述 + `#话题`（按需查 `yxer query activities`）；
     - **快手**：标题 + 描述中的 `#话题` **必须先通过 `yxer query topics <account_id> --type video --query <关键词>` 实时查询精确匹配**平台真实话题池；
     - **哔哩哔哩**：高信息密度复盘长标题（`80` 字内）+ 深度简介 + `yxer query categories` 真实垂直分区 ID + `1 - 10` 个高权 `tags`。
   - **6 大全网搜索 / 资讯 / 社媒同步视频平台（严守各端字数、分类与声明 Schema）**：
     - **知乎**：标题 `5 - 50` 字（理性洞察/问题视角）+ 描述 `1 - 500` 字 + 必填 `category`（通过 `yxer query categories <id> --type video --record` 选 `科技互联网` 等垂直分类）+ `createType: 1` 原创；
     - **头条号**：标题 `1 - 30` 字（直击利益/反常识钩子）+ 描述 `1 - 400` 字 + 必填 `tags`（`1 - 5` 个精准 AI/商业标签）+ `declaration: 1`（自行拍摄）+ `visibleType: 0` + `pubType: 1`；
     - **企鹅号**：标题 + **描述严格 `<= 300` 字以内**（腾讯后端接口强校验摘要 0 到 300 字，超限报 `-50313`）+ 必填 `tags`（`1 - 10` 个）+ 必填级联 `category`（通过 `yxer query categories <id> --type video --record` 选 `科技 -> 科技前沿 / 互联网` 等两级完整路径）+ `pubType: 1`（`createType: 1` 仅在账号开通 `video_original` 权益时启用，否则设 `0`）；
     - **新浪微博**：标题 `1 - 80` 字 + 描述 `1 - 2000` 字（末尾带 `#话题#` 微博双井号格式）+ **`createType: 0`（注意微博 `0` 为原创、`1` 为转载）** + 必先查询 `yxer query location-privilege <id>`，当 `statement_required == true` 时显式填写 `statement: {"type": "no_annotation"}`（或匹配选项 ID）；
     - **搜狐视频**：标题 + 描述 + `tags`（`3 - 6` 个）+ `declaration: 0` + `pubType: 1`；
     - **百家号**：标题 `1 - 30` 字 + 描述严格 **`1 - 100` 字以内**（极简核心卖点，切勿超百字导致校验失败）+ `tags`（`1 - 6` 个）+ `pubType: 1` + 同时传入横版 `cover` 与竖版 `verticalCover`（高权益首发 `first_exclusive_publish_v2` 仅在账号具备对应权限时填写，普通号省略）。
   - **配套图文阵地（CSDN 文章，可选随同分发）**：
     - 蚁小二 CLI 中 **CSDN 仅支持 `article` 文章模式，不支持 `video` 视频**；
     - 当配置启用 `CSDN` 时，基于本期视频的口播逐字稿精修为结构清晰的 HTML 技术/商业深度文章（`title` `5 - 100` 字 + `desc` 摘要 + `content` HTML 正文 + 横版 `covers` + `tags` + `createType: 1` 原创 + `pubType: 1`），通过 `yxer publish article CSDN` 同步吃透技术搜索流量。
3. **描述词分点空行排版铁律（全平台通用）**：
   - 凡是描述词/正文中出现 `1、2、3、4`（或 `1. 2. 3. 4.`）分点要点，**每条必须独立换行，且每一条后面必须再空一行（`\n\n`）**，段落与末尾话题区之间留出清晰呼吸感，保证手机端清爽易读（**严禁使用 `~` 波浪号**）。

---

## 四、 Step 3：4K 60fps 分平台无损画质红线（绝不一刀切降画质）

**严禁为了迁就某一个平台的单文件上限，把其他平台一起压缩降画质！** 严格按各平台真实单文件上限分平台独立处理：

| 平台 | 单视频大小上限 | 执行策略 |
| :--- | :--- | :--- |
| **抖音** | **8 GB** | 原片未超 8 GB，**100% 原片无损直传**（保留原始 4K/1080P、60fps 与码率） |
| **小红书** | **10 GB** | 原片未超 10 GB，**100% 原片无损直传** |
| **快手** | **10 GB** | 原片未超 10 GB，**100% 原片无损直传** |
| **哔哩哔哩** | **8 GB**（千粉后 16 GB） | 原片未超上限，**100% 原片无损直传** |
| **头条号** | **16 GB** | 原片未超上限，**100% 原片无损直传** |
| **知乎 / 企鹅号 / 百家号 / 搜狐视频** | **4 GB** | 原片 `<= 4 GB` 100% 无损直传；超过 4 GB 时单独生成高码率贴限版，绝不连累大上限平台 |
| **微信视频号 / 新浪微博（普通号）** | **2 GB** | **仅当原片超过 2 GB 确实传不上去时**，只单独为超限平台生成一份紧贴上限（`1.5 - 1.8 GB`）的高质量软编版（`libx264` 高画质），**绝不连累其他平台**，并提前告知用户 |

- **资源复用优化**：同一画质版本的视频与封面只需通过 `yxer upload --auto-meta --record --json` 上传一次，获取 `_notice.resultId` 后可直接在所有共用该画质的平台表单中复用，大幅节省上传耗时。
- **封面体积红线**：微信视频号封面不能超过 `512 KB`，上传时必须执行 `yxer upload --file <竖版封面> --platform 视频号 --usage cover --auto-meta --record --json`，由 CLI 自动合规压缩上传；百家号主封面上限 `5 MB`。

---

## 五、 Step 4：统一发布设置与 `yxer` 安全执行门禁

1. **全矩阵默认发布配置**（按各平台真实 Schema 精准写入，可在 `config.local.json` 覆盖）：
   - **立即发布**：不传 `scheduledTime`；支持 `pubType` 的平台固定设为 `pubType: 1`；
   - **公开可见**：抖音、小红书、快手、头条号设 `visibleType: 0`；其余平台默认公开；
   - **开启原创声明**：
     - 小红书 `createType: 1`、视频号 `createType: 1`、B 站 `createType: 1`、知乎 `createType: 1`、CSDN `createType: 1`；
     - **新浪微博 `createType: 0`**（微博 `0` 代表原创，切勿误写为 `1`）；
     - 头条号 `declaration: 1`（自行拍摄）；
     - 企鹅号 `createType: 1`（仅在开通视频原创权益时）否则 `0`；百家号高权益首发按账号实际能力填写或省略；
   - **禁止他人下载**：抖音 `allow_save: 0`、快手 `allow_download: false`；
   - **关联粉丝群聊（小红书）**：若配置了 `xhsGroupName`，通过 `yxer query groups <account_id> --record --json` 实时拉取真实群聊对象并写入 `contentPublishForm.group`。
2. **严格执行 `yxer` 安全门禁（禁止跳步）**：
   1. `yxer upload --file ... --auto-meta --record --json` 上传全部所需视频与封面，记录每个 `_notice.resultId`；
   2. 按平台动态字段需求执行 `yxer query ... --record --json`（如快手 `topics`、小红书 `groups`、B 站 / 知乎 / 企鹅号 `categories`、新浪微博 `location-privilege`）；
   3. 逐平台运行 `yxer publish form start` → `account` → `set` / `choose` → `verify` → `export` 导出标准 `payload.json`；
   4. 严格保持一致通道参数（如 `--publish-channel local`）执行 `yxer validate` 与 `yxer publish ... --dry-run`；
   5. 将最终预览（账号、封面方向、标题、正文、热点标签、原创/禁下载/群聊/声明设置、发布通道）展示给用户确认（若用户当次已明确授权免确认补发，则在全部 `dry-run` 通过后直接执行）；
   6. 执行正式 `yxer publish`，并通过 `yxer query details <taskSetId> --json` 追踪各平台真实最终状态（`upload → review/transcoding → success`）；若遇某平台官方新号风控验证拦截或权益限制，如实汇报报错并提供官方创作者中心直达链接，**绝不绕过安全验证**。
