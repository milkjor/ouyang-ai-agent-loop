> 🌐 **在线交互版使用手册（GitHub Pages）**：https://milkjor.github.io/ouyang-ai-agent-loop/
> 📦 **一键下载整合包**：[Ouyang_AI_Agent_Loop_Skills_Kit_v1.0.zip](./Ouyang_AI_Agent_Loop_Skills_Kit_v1.0.zip)

# Ouyang AI Agent Loop 套件：使用场景与实操方法手册（v1.0）

> **适用环境**：Google Antigravity (AGY) / Claude Code / Codex / Cursor 等支持 `.agents/skills/` 规范的 AI Agent 工作台。
> **数据更新基准**：已增量同步至 **`2026/12/31 凌晨增量`**（**7 套模块化 Skills + 6 个自动化脚本**，新增独立 **M7 反重力 Gemini 5 层反惯性纠偏器 `ouyang-anti-inertia-breaker`**，完整收录**跨模型「对话 ID」对抗审校法**、Sakugabooru API-first CLI、`eyecannndy.com` 运镜技法库、Kling PE/Skills 文档、4–5s 探针 / 15s vs 45s 降智实测、改 Skill 先备份及 GPT+ChatCut 自动剪辑补 B-roll 闭环）。
> **当前状态**：本套 7 个模块化 Skills 可通过根目录一键安装脚本 [install_skills.ps1](./install_skills.ps1) 部署至 `~/.agents/skills/`，并提供精简脱敏的公开套件包 `Ouyang_AI_Agent_Loop_Skills_Kit_v1.0.zip`。

---

## 一、快速上手：3 分钟完成首次接入

### 1. 解压与安装（如迁移到新电脑或分享给团队）
解压 `Ouyang_AI_Agent_Loop_Skills_Kit_v1.0.zip` 后，右键使用 PowerShell 运行根目录下的 `install_skills.ps1`，即可将 7 个 Skill 自动安装到当前用户的 `~/.agents/skills/` 目录（支持安全幂等重装）：

```powershell
powershell -ExecutionPolicy Bypass -File .\install_skills.ps1
```

### 2. 环境依赖检查（仅运行辅助脚本时需要）
- **Python 3.10+**（已验证 3.13 通过）
- **Pillow**（仅用于四宫格拼图与抽帧律表）：`pip install pillow`
- **FFmpeg**（仅用于视频 1fps / 12fps 抽帧自检）：确保 `ffmpeg` 在系统 `PATH` 中（或已安装 TraceMemo / 剪映等自带版本）

---

## 二、9 大核心使用场景与一步到位操作指南

下表帮助你根据手头需求，直接定位该用哪一个 Skill、哪一个脚本、以及发给 AI 的标准触发话术：

| 序号 | 你的实际使用场景 | 调用模块（Skill） | 配套脚本 / 工具 | 一句话触发指令示例（直接复制给 AI） |
| --- | --- | --- | --- | --- |
| **场景 1** | **从零开启一部 AI 短片 / 番剧 / 漫剧项目** | `ouyang-ai-film-router` | `init_film_workspace.py` | 「调用 `ouyang-ai-film-router`，在 `D:\MyFilm` 初始化一个赛博武侠短片项目，生成 `AGENTS.md` 和独立审美偏好页。」 |
| **场景 2** | **缺创意 / 查专业作画参考 / 防模型惯性** | `ouyang-taste-radar` | `build_taste_board_html.py` + `sakugabooru_cli.py` | 「调用 `ouyang-taste-radar`，用 `sakugabooru_cli.py` 按标签查作画参考片段并对齐术语；聊完创意再帮我找影史参考片，先读我的《审美与质检标准文档》且不要夸夸。」 |
| **场景 3** | **多镜头画风不统一 / 想建立专属 Midjourney 风格板** | `ouyang-styleboard-previs` | Pinterest + `/monid` + `ego-browser` | 「调用 `ouyang-styleboard-previs`，帮我按这 2 张种子图去 Pinterest 找 50 张高赞同类图，筛出 15 张建 MJ `--p` 风格板，并给我精简后的主体提示词。」 |
| **场景 4** | **视频模型只支持单首帧，但我要同时锁定人物+场景+道具** | `ouyang-styleboard-previs` | `pack_quad_asset_sheet.py` | 「调用 `ouyang-styleboard-previs`，用四宫格脚本把这四张资产图拼成单张 16:9 首帧，并写明开场切镜调用说明。」 |
| **场景 5** | **写 45 秒院线级 2D 动画 / 3D CG 高密度故事流提示词** | `ouyang-story-director` | `aesthetic-preferences.md` + `golden-story-prompts.md` | 「调用 `ouyang-story-director`，先读审美偏好页和标杆范本，帮我写一段 45 秒 2D 剧场版打斗故事流提示词（含帧级声画统筹），同时抽最难的 4 秒出试拍切片。」 |
| **场景 6** | **试片崩坏 / 动作肌无力 / 想局部修改但不破坏好镜头** | `ouyang-frame-qa-surgeon` | `build_frame_grid.py` + `/grill-me` | 「调用 `ouyang-frame-qa-surgeon`，把 `shot01.mp4` 按 1fps 拼总览图，并对 8s~10.5s 打斗段抽 12fps 律表自检；然后用 `/grill-me` 对齐修改意见，仅做外科手术式局部改词。」 |
| **场景 7** | **零手动剪辑成片 / 给已读素材建顶层索引库** | `ouyang-frame-qa-surgeon` | `update_asset_index.py` + HyperFrames / ChatCut | 「调用 `ouyang-frame-qa-surgeon`，把通过质检的这 5 条镜头登记进 `asset-index.json`，再用 HyperFrames / ChatCut MCP 组装带字幕与节奏卡点的成片。」 |
| **场景 8** | **刚才聊了一百轮踩坑了，想把经验沉淀到 Skill 防复发** | `ouyang-skill-evolver` | 新开会话 B + `/learn` + 干净子代理 | 「（改前先 Git 备份，新开干净窗口）调用 `ouyang-skill-evolver`，读取工作会话 ID `<填入ID>` 做 `/learn` 复盘，并派无记忆干净子代理做 One-Shot 盲测。」 |
| **场景 9** | **写了《故事圣经》反重力/Gemini 仍惯性跑偏（雨夜/泛词失效）** | `ouyang-anti-inertia-breaker` | `references/anti-inertia-templates.md` | 「调用 `ouyang-anti-inertia-breaker`，用模板 1 把这个 Antigravity 对话 ID `<填入ID>` 交给 GPT 读取并交叉复盘挑刺，输出完整纠偏指导文档回喂给 Gemini。」 |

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

## 四、6 个内置 Python 自动化脚本命令行速查

所有脚本均位于 `03_可安装Skills套件/<skill名>/scripts/`（安装后位于 `~/.agents/skills/<skill名>/scripts/`）：

### 1. 一键初始化影视项目工作台
```bash
python init_film_workspace.py --dir "D:\MyFilm\Demo01" --title "天穹炽翼_试拍"
```
> 自动创建 Git 仓库、`AGENTS.md`（含精确术语、禁止夸夸、先读标准文档等 6 条准则）、`references/aesthetic-preferences.md`、`references/story-seeds.md`、`asset-index.json` 与标准子目录。

### 2. 生成本地交互式 HTML 拉片打标看板
```bash
python build_taste_board_html.py --input samples.json --output taste_board.html
```
> 浏览器直接打开 `taste_board.html`，支持按标签/范式筛选、点亮 `♥ 喜欢`、随手写直觉感想，一键导出 `liked_taste_annotations.json` 交给 AI 反推审美偏好页。

### 3. Sakugabooru 作画检索与看片

安装后，在项目目录打开 PowerShell。用 Python 标准库访问[公开 API](https://www.sakugabooru.com/help/api)，无需 API Key。下面的命令会查冲击帧，按评分取五条，生成可筛选、收藏和记笔记的本地看板。

```powershell
$tools = "$HOME/.agents/skills/ouyang-taste-radar/scripts"
python "$tools/sakugabooru_cli.py" tags --name impact --limit 5
python "$tools/sakugabooru_cli.py" search --tags "冲击帧 rating:s order:score" --limit 5 --out sakuga_hits.json
python "$tools/build_taste_board_html.py" --input sakuga_hits.json --output sakuga_board.html
```

打开 `sakuga_board.html` 查看原帖。也可以把“冲击帧”改为“角色表演”或站内标签，如 `smears`。中文词表用 `aliases` 查看。查下一页加 `--page 2`，需要标准输出 JSON 时用 `--json`。

```powershell
python "$tools/sakugabooru_cli.py" aliases
python "$tools/sakugabooru_cli.py" show --id 165486 --json
```

如需保存有权使用的单条素材，将编号替换为选中的帖子，运行 `python "$tools/sakugabooru_cli.py" download --id 165486 --out-dir references/sakuga_clips`。已有文件默认保留。详见 [M1 的检索说明](./03_可安装Skills套件/ouyang-taste-radar/SKILL.md)。

### 4. 单图四宫格多资产首帧打包
```bash
python pack_quad_asset_sheet.py --tl char.png --tr scene.png --bl weapon.png --br fx.png --out quad_first_frame.png
```
> 输出 1920×1080 标准 16:9 四宫格图，完美破解仅支持单首帧视频模型的多资产一致性约束。

### 5. 视频低 Token 抽帧总览 & 12fps 动画律表生成
```bash
# 模式 A：全片 1fps 网格总览图（单张仅耗约 1000 Token）
python build_frame_grid.py --video preview.mp4 --fps 1 --cols 5 --out qa_1fps.jpg

# 模式 B：关键细节段 0.3s 抽帧 / 打斗高潮段 12fps 动画律表
python build_frame_grid.py --video preview.mp4 --fps 3.33 --start 6.0 --duration 4.0 --cols 5 --out qa_detail_0p3s.jpg
python build_frame_grid.py --video preview.mp4 --fps 12 --start 8.0 --duration 2.5 --cols 6 --out qa_12fps.jpg
```

### 6. 顶层素材索引登记与关键词检索
```bash
# 登记已读/通过质检的素材
python update_asset_index.py --index asset-index.json --file "renders/finals/shot01.mp4" --tags "2D打斗,冲击帧,夕阳逆光" --summary "高楼天台近身过招，9.2秒含2帧黑白冲击帧"

# 跨项目快速检索历史素材
python update_asset_index.py --index asset-index.json --search "冲击帧"
```

---

## 五、高频避坑清单（来自实证踩坑总结）

1. **为什么不要在即梦网页里跑 Wan 3.0？**
   即梦会自动强改你的提示词，把高密度动画提示词改写成廉价 TV 番。跑 Wan 3.0 务必走**阿里云百炼 CLI** 并关闭提示词自动改写优化。
2. **为什么严禁让 GPT-6.3 Astra 写剧情、分镜或精简创作型 Skill？（2026/12/27 重要纠偏）**
   **Astra / GPT-6.3** 的过度精炼通病会把带布光、前中后景、浅景深的完整段落压成几个字，直接吞掉专业知识；它**只适合做工程 CLI 与严格执行既有 Skill**。写创作、镜头语言、以及重构创作型 Skill 主力首选 **`Gemini Carbon (High)`**（长思考慢但质量最强），日常均衡可选 **`Gemini Neon (xHigh / High)`**（显式指定场景防默认雨夜）。
3. **为什么核心创作必须在单主对话、且控制在 400K 上下文内？**
   无上下文子代理做创作极易受惯性影响产出浓重「AI 味」，并发 Swarm/子代理只用于批量工程/检索/核验；同时即便模型支持 1M 上下文，也应**控制在 400K 以内**并维持**单份核心创作文档（故事圣经）**，阶段收口即主动压缩/`/clear`。
4. **为什么启动复杂任务前先发“防偏起手式”？**
   先发：*「先别动手。用你自己的话、用大白话复述一遍，你认为我的目标是什么、我真正想解决的问题是什么。看完再执行。」*可显著降低理解偏差与提前停工。
5. **为什么不能在超长对话里贪重置原地反复改 Skill？**
   实测原地携带并反复覆盖修改极易把 Skill 改炸！每次改动核心 `SKILL.md` 前**必须先做 Git / 快照备份**；复制对话 ID，新开干净会话 B 跑 `/learn` 修订，再派**无记忆干净子代理**做 One-Shot 盲测通过才合入。
6. **为什么 Midjourney 图片经常加载不出来、搜图总跑偏、多 `--p` 码别乱叠？**
   代理节点触发 Cloudflare 拦截时把 MJ 设为**直连**即可；挂 `--p` 后坚持**极简提示词**（有时 `--p` + 几个字即可）；避免无意义叠加多个 `--p` 码稀释核心风格权重；让 Agent 去 MJ 搜图时注意模型审美偏置，显式加上排除约束（如“不要西方人面孔”）。
7. **为什么普通创意 Skill 越写越没用？如何设计「3 + 1」+ `CLI + 语义数据库`？**
   普通创意 Skill 敌不过大模型惯性，真正有效的是把 **300+ 本访谈/教材级专业知识**沉淀为 `Skill + CLI + 语义数据库`：`L1` 通用流程+无创意教科书（给 Agent 读）→ `L2` 精确专业术语+展开+短例（激活模型参数；**`AGENTS.md` 第一条铁律：必须使用精确术语**）→ `L3` 具体资料库+语义检索库（默认不主动全量翻读） + **`+1` 独立个人“导演风格”文档（AI 进场先读）**。
8. **Kling 4.5 探针策略、即梦多参踩坑与自动剪辑补 B-roll（2026/12/30 晚间）**：
   参考 [Kling 官方 PE / Skills 文档](https://klingai.com/document-api/api/get-started/kling-skills)。**4–5s 探针稳定度显著优于 45s 直出**；同一提示词下 **15s 正常而 45s 易发糊/退化**，遇降智**先做 `15s vs 45s` 对照实验**并优先切回 **15s 短段拼接**；即梦「多参」模式仍可能强锚定/退回首帧，需保留四宫格/短段兜底；不同平台端在可生成性与水印策略上存在差异。有开放 API 的参考站坚持 **API-first 封装 CLI 按需调用**（勿盲目全量爬库）。自动剪辑方面，三大主力模型无本质差距，**工程型模型（GPT）搭工具链既快又稳，工具首选 ChatCut**，并预留「审片后补过渡/填充素材（B-roll）」闭环。
9. **为什么必须「禁止夸夸」+「动手前先读独立《审美与质检标准文档》」？**
   AI 面对穿帮视频仍爱捧杀（“太棒了/哇塞”），往往是因为缺乏显式打分标准且依赖泛泛记忆。务必在 `AGENTS.md` 与质检流程中显式禁止夸夸、要求客观挑错，并强制动手前先读 `references/aesthetic-preferences.md`。

---

## 六、核心工具与开源仓库直达表

- **Agent Skills 与编排**：[mattpocock/skills](https://github.com/mattpocock/skills) ｜ [QingYunA/answer-me-with-html](https://github.com/QingYunA/answer-me-with-html) ｜ [jtydhr88/screenwriting-skills](https://github.com/jtydhr88/screenwriting-skills) ｜ [code-yeongyu/oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent) ｜ [skills.sh](https://www.skills.sh/)
- **采集与自动化**：[monid-ai/monid](https://github.com/monid-ai/monid) ｜ [lite.ego.app](https://lite.ego.app/) ｜ [yt-dlp](https://github.com/yt-dlp/yt-dlp) ｜ [konbakuyomu/smartsearch](https://github.com/konbakuyomu/smartsearch) ｜ [飞书 CLI](https://www.feishu.cn/feishu-cli)
- **视频模型与视听词典**：[Kling 官方 PE / Skills](https://klingai.com/document-api/api/get-started/kling-skills) ｜ [Eyecannndy 运镜技法库](https://eyecannndy.com/) ｜ [MIT Film Lexicon](https://shea.mit.edu/ramparts/commentaryguides/glossary/filmlexicon.htm) ｜ [Sakugabooru（已内置 CLI）](https://www.sakugabooru.com/) ｜ [Tingxing.ai 提示词库](https://tingxing.ai/prompts) ｜ [百炼提示词指南](https://docs.bailian.console.aliyun.com/zh/model-studio/happywan-video-generation-prompt-guide) ｜ [火山方舟 Skills](https://docs.volcengine.com/docs/ark/ark-document-skills?lang=zh) ｜ [MiniMax-H3](https://github.com/MiniMax-AI/MiniMax-H3) ｜ [RunningHub](https://www.runninghub.ai)
- **空间预演与代码剪辑**：[Three.js](https://threejs.org/) ｜ [MadGeniusPrevis](https://www.madgeniusprevis.com/app) ｜ [Mirage Tesseract](https://github.com/mirage-hq/Tesseract) ｜ [Remotion](https://github.com/remotion-dev/remotion) ｜ [HyperFrames](https://github.com/heygen-com/hyperframes) ｜ [ChatCut](https://chatcut.io/) ｜ [剪映 Skills](https://www.capcut.cn/skills?from=nav) ｜ [DaVinci Resolve MCP](https://github.com/samuelgursky/davinci-resolve-mcp) ｜ [MusicDL](https://github.com/CharlesPikachu/musicdl)
- **算力中转网关**：[Wei-Shaw/sub2api](https://github.com/Wei-Shaw/sub2api) ｜ [pingdotgg/t3code](https://github.com/pingdotgg/t3code)

> 详细 SOP 架构与模块契约请参阅：[02_AI_Agent_Loop模块化SOP手册/AI_Agent_Loop模块化总架构与全流程SOP手册.md](./02_AI_Agent_Loop模块化SOP手册/AI_Agent_Loop模块化总架构与全流程SOP手册.md)。
