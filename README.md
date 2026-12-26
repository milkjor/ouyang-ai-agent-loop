> 🌐 **在线交互版使用手册（GitHub Pages）**：https://milkjor.github.io/ouyang-ai-agent-loop/
> 📦 **一键下载整合包**：[Ouyang_AI_Agent_Loop_Skills_Kit_v1.0.zip](./Ouyang_AI_Agent_Loop_Skills_Kit_v1.0.zip)

# Ouyang AI Agent Loop 套件：使用场景与实操方法手册（v1.0）

> **适用环境**：Google Antigravity (AGY) / Claude Code / Codex / Cursor 等支持 `.agents/skills/` 规范的 AI Agent 工作台。
> **数据更新基准**：已增量同步至 `2026/12/25 12:20:35`（累计提取 `6,409` 条记录，新增 `12/25` 午间「3+1 Skill 分层架构」与「影史对标迁移五步法」实证更新）。
> **当前状态**：本套 6 个模块化 Skills 已全部同步安装至 `C:\Users\Administrator\.agents\skills\`，并在本目录下提供完整离线压缩包与一键安装脚本 [install_skills.ps1](./install_skills.ps1)。

---

## 一、快速上手：3 分钟完成首次接入

### 1. 解压与安装（如迁移到新电脑或分享给团队）
解压 `Ouyang_AI_Agent_Loop_完整整合包_v1.0.zip` 后，右键使用 PowerShell 运行根目录下的 `install_skills.ps1`，即可将 6 个 Skill 自动安装到当前用户的 `~/.agents/skills/` 目录：

```powershell
powershell -ExecutionPolicy Bypass -File .\install_skills.ps1
```

### 2. 环境依赖检查（仅运行辅助脚本时需要）
- **Python 3.10+**（已验证 3.13 通过）
- **Pillow**（仅用于四宫格拼图与抽帧律表）：`pip install pillow`
- **FFmpeg**（仅用于视频 1fps / 12fps 抽帧自检）：确保 `ffmpeg` 在系统 `PATH` 中（或已安装 TraceMemo / 剪映等自带版本）

---

## 二、8 大核心使用场景与一步到位操作指南

下表帮助你根据手头需求，直接定位该用哪一个 Skill、哪一个脚本、以及发给 AI 的标准触发话术：

| 序号 | 你的实际使用场景 | 调用模块（Skill） | 配套脚本 / 工具 | 一句话触发指令示例（直接复制给 AI） |
| --- | --- | --- | --- | --- |
| **场景 1** | **从零开启一部 AI 短片 / 番剧 / 漫剧项目** | `ouyang-ai-film-router` | `init_film_workspace.py` | 「调用 `ouyang-ai-film-router`，在 `D:\MyFilm` 初始化一个赛博武侠短片项目，生成 `AGENTS.md` 和独立审美偏好页。」 |
| **场景 2** | **缺创意 / 觉得 AI 总是出“雨夜、巨鲸、环绕镜头”** | `ouyang-taste-radar` | `build_taste_board_html.py` + `/monid` | 「调用 `ouyang-taste-radar`，先做拉片打标；聊完创意后帮我找影史上类似形式的经典参考片，再把该形式迁移到我们的创意里并注入我的独立导演风格文档。」 |
| **场景 3** | **多镜头画风不统一 / 想建立专属 Midjourney 风格板** | `ouyang-styleboard-previs` | Pinterest + `/monid` + `ego-browser` | 「调用 `ouyang-styleboard-previs`，帮我按这 2 张种子图去 Pinterest 找 50 张高赞同类图，筛出 15 张建 MJ `--p` 风格板，并给我精简后的主体提示词。」 |
| **场景 4** | **视频模型只支持单首帧，但我要同时锁定人物+场景+道具** | `ouyang-styleboard-previs` | `pack_quad_asset_sheet.py` | 「调用 `ouyang-styleboard-previs`，用四宫格脚本把这四张资产图拼成单张 16:9 首帧，并写明开场切镜调用说明。」 |
| **场景 5** | **写 45 秒院线级 2D 动画 / 3D CG 高密度故事流提示词** | `ouyang-story-director` | `aesthetic-preferences.md` + `golden-story-prompts.md` | 「调用 `ouyang-story-director`，先读审美偏好页和标杆范本，帮我写一段 45 秒 2D 剧场版打斗故事流提示词（含帧级声画统筹），同时抽最难的 4 秒出试拍切片。」 |
| **场景 6** | **试片崩坏 / 动作肌无力 / 想局部修改但不破坏好镜头** | `ouyang-frame-qa-surgeon` | `build_frame_grid.py` + `/grill-me` | 「调用 `ouyang-frame-qa-surgeon`，把 `shot01.mp4` 按 1fps 拼总览图，并对 8s~10.5s 打斗段抽 12fps 律表自检；然后用 `/grill-me` 对齐修改意见，仅做外科手术式局部改词。」 |
| **场景 7** | **零手动剪辑成片 / 给已读素材建顶层索引库** | `ouyang-frame-qa-surgeon` | `update_asset_index.py` + HyperFrames / ChatCut | 「调用 `ouyang-frame-qa-surgeon`，把通过质检的这 5 条镜头登记进 `asset-index.json`，再用 HyperFrames / ChatCut MCP 组装带字幕与节奏卡点的成片。」 |
| **场景 8** | **刚才聊了一百轮踩坑了，想把经验沉淀到 Skill 防复发** | `ouyang-skill-evolver` | 新开会话 B + `/learn` + 干净子代理 | 「（新开干净窗口）调用 `ouyang-skill-evolver`，读取工作会话 ID `<填入ID>` 做 `/learn` 复盘，按反屎山 5 项清单修订 Skill，并派无记忆干净子代理做 One-Shot 盲测。」 |

---

## 三、4 套高频端到端组合配方（Workflow Recipes）

### 配方 A：单人极速爆款短片 MVP（低成本测流量，只赌第一集）
- **适用对象**：个人自媒体博主、小红书/抖音起号测爆款。
- **组合链路**：`M1（评论区抓猎奇一句话故事）` → `M3（Kling 4.5 4秒试拍 Gate → 45秒高密度故事流直出含原生配乐）` → `M4（1fps 拼图自检 + 外科手术微调）`。
- **关键提速点**：不做冗余分镜图、不做复杂多角色三视图，单靠 1 张高审美首帧 + 强反转故事流 15 分钟内出样片。

### 配方 B：院线级 2D 连续番剧 / 超能力打斗大片
- **适用对象**：商业短片团队、高质量同人/原创番剧制作。
- **组合链路**：`Router（初始化 AGENTS.md）` → `M2（MJ 15图 --p 风格主板 + 四宫格资产首帧 + 复杂站位 Three.js 调度图）` → `M3（“道·法·器” + 一拍二/一拍一/顿帧一拍三 + 1–2 帧黑白冲击帧 + 后期撮影，分段接尾帧续写）` → `M4/M5（12fps 律表精修 + 顶层索引 + ChatCut/剪映/达芬奇 MCP 成片）`。

### 配方 C：零抽卡纯代码科普 / MG 动效流水线
- **适用对象**：知识科普、产品发布、数据可视化短视频。
- **组合链路**：`M1（自动抓热榜选题）` → `M5（Remotion 或 HyperFrames 代码+SVG 直出动画 + Python 合成音效 + TTS 配音 → 浏览器按时间线区块预览微调）`。

### 配方 D：周级自进化个人导演工作台
- **适用对象**：高频日更创作者，希望 AI 越用越懂自己口味且“绝不堆屎山”。
- **组合链路**：每完成 3~5 条作品 → 启动 `M6（AB 双会话隔离 `/learn`）`：通用流程问题修 `SKILL.md`，画风节奏口味只改 `aesthetic-preferences.md` → 派干净子代理 One-Shot 盲测验收。

---

## 四、5 个内置 Python 自动化脚本命令行速查

所有脚本均位于 `03_可安装Skills套件/<skill名>/scripts/`（以及本机 `C:\Users\Administrator\.agents\skills\<skill名>/scripts/`）：

### 1. 一键初始化影视项目工作台
```bash
python init_film_workspace.py --dir "D:\MyFilm\Demo01" --title "天穹炽翼_试拍"
```
> 自动创建 Git 仓库、`AGENTS.md`、`references/aesthetic-preferences.md`、`references/story-seeds.md`、`asset-index.json` 与标准子目录。

### 2. 生成本地交互式 HTML 拉片打标看板
```bash
python build_taste_board_html.py --input samples.json --output taste_board.html
```
> 浏览器直接打开 `taste_board.html`，支持按标签/范式筛选、点亮 `♥ 喜欢`、随手写直觉感想，一键导出 `liked_taste_annotations.json` 交给 AI 反推审美偏好页。

### 3. 单图四宫格多资产首帧打包
```bash
python pack_quad_asset_sheet.py --tl char.png --tr scene.png --bl weapon.png --br fx.png --out quad_first_frame.png
```
> 输出 1920×1080 标准 16:9 四宫格图，完美破解仅支持单首帧视频模型的多资产一致性约束。

### 4. 视频低 Token 抽帧总览 & 12fps 动画律表生成
```bash
# 模式 A：全片 1fps 网格总览图（单张仅耗约 1000 Token）
python build_frame_grid.py --video preview.mp4 --fps 1 --cols 5 --out qa_1fps.jpg

# 模式 B：打斗高潮段 12fps 动画律表（精准检查一拍一/冲击帧/穿模）
python build_frame_grid.py --video preview.mp4 --fps 12 --start 8.0 --duration 2.5 --cols 6 --out qa_12fps.jpg
```

### 5. 顶层素材索引登记与关键词检索
```bash
# 登记已读/通过质检的素材
python update_asset_index.py --index asset-index.json --file "renders/finals/shot01.mp4" --tags "2D打斗,冲击帧,夕阳逆光" --summary "高楼天台近身过招，9.2秒含2帧黑白冲击帧"

# 跨项目快速检索历史素材
python update_asset_index.py --index asset-index.json --search "冲击帧"
```

---

## 五、高频避坑清单（来自 4,612 条实证踩坑总结）

1. **为什么不要在即梦网页里跑 Wan 3.0？**
   即梦会自动强改你的提示词，把高密度动画提示词改写成廉价 TV 番。跑 Wan 3.0 务必走**阿里云百炼 CLI** 并关闭提示词自动改写优化。
2. **为什么不要让 GPT-6.3 Astra 直接精简打斗提示词？**
   Astra 写 Skill 极精炼老实，但写打戏提示词爱“自作聪明”删减核心动作与物理因果；写视频故事提示词主力首选 **Gemini Neon (High)** 或 **Carbon**（但记得显式写明场景，防 Neon 默认塞雨夜）。
3. **为什么不能在干活的同一个长对话里顺手改 Skill？**
   长对话存在上下文腐烂与隐性记忆；务必复制对话 ID，新开干净会话 B 跑 `/learn` 修订，再派**无记忆干净子代理**做 One-Shot 盲测通过才合入。
4. **为什么 Midjourney 图片经常加载不出来？**
   代理节点触发了 Cloudflare 拦截，在软路由或代理规则中把 MJ 设为**直连**即可。
5. **为什么普通创意 Skill 越写越没用？如何设计可长期维护的「3 + 1」结构？**（`2026/12/25` 最新定型）
   普通创意 Skill 敌不过大模型惯性，真正有效的是往 Skill 里**塞入教科书级专业知识**，并严格按「3 + 1」分层（可拆可合）：**L1 通用流程+无创意教科书** → **L2 专业术语+展开+短例** → **L3 具体资料库（默认不让 AI 主动翻读）** + **独立个人“导演风格”文档（AI 进场第一步先读，绝不混入前三层）**。

---

## 六、核心工具与开源仓库直达表

- **Agent Skills 与编排**：[mattpocock/skills](https://github.com/mattpocock/skills) ｜ [QingYunA/answer-me-with-html](https://github.com/QingYunA/answer-me-with-html) ｜ [jtydhr88/screenwriting-skills](https://github.com/jtydhr88/screenwriting-skills) ｜ [code-yeongyu/oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent) ｜ [skills.sh](https://www.skills.sh/)
- **采集与自动化**：[monid-ai/monid](https://github.com/monid-ai/monid) ｜ [lite.ego.app](https://lite.ego.app/) ｜ [yt-dlp](https://github.com/yt-dlp/yt-dlp) ｜ [konbakuyomu/smartsearch](https://github.com/konbakuyomu/smartsearch) ｜ [飞书 CLI](https://www.feishu.cn/feishu-cli)
- **视频模型与视听词典**：[MIT Film Lexicon](https://shea.mit.edu/ramparts/commentaryguides/glossary/filmlexicon.htm) ｜ [Sakugabooru](https://www.sakugabooru.com/) ｜ [Tingxing.ai 提示词库](https://tingxing.ai/prompts) ｜ [百炼提示词指南](https://docs.bailian.console.aliyun.com/zh/model-studio/happywan-video-generation-prompt-guide) ｜ [火山方舟 Skills](https://docs.volcengine.com/docs/ark/ark-document-skills?lang=zh) ｜ [MiniMax-H3](https://github.com/MiniMax-AI/MiniMax-H3) ｜ [RunningHub](https://www.runninghub.ai)
- **空间预演与代码剪辑**：[Three.js](https://threejs.org/) ｜ [MadGeniusPrevis](https://www.madgeniusprevis.com/app) ｜ [Mirage Tesseract](https://github.com/mirage-hq/Tesseract) ｜ [Remotion](https://github.com/remotion-dev/remotion) ｜ [HyperFrames](https://github.com/heygen-com/hyperframes) ｜ [ChatCut](https://chatcut.io/) ｜ [剪映 Skills](https://www.capcut.cn/skills?from=nav) ｜ [DaVinci Resolve MCP](https://github.com/samuelgursky/davinci-resolve-mcp) ｜ [MusicDL](https://github.com/CharlesPikachu/musicdl)
- **算力中转网关**：[Wei-Shaw/sub2api](https://github.com/Wei-Shaw/sub2api) ｜ [pingdotgg/t3code](https://github.com/pingdotgg/t3code)

> 完整 48 项出处溯源（含精确微信群消息编号）请参阅：[01_数据清洗与分析/数据清洗与全量信息源溯源分析报告.md](./01_数据清洗与分析/数据清洗与全量信息源溯源分析报告.md)。
