# 模块化 AI Agent Loop 架构与端到端标准作业程序（SOP 手册）

> **编制依据**：基于公开实证语料与多轮项目实战沉淀整理，已增量同步至 **`2026/12/31 凌晨增量`**（共 **7 套模块化 Skills + 6 个自动化脚本**，覆盖 `1,000+` 提示词视频库、`300+` 本权威访谈/教科书语义库方法论、Sakugabooru API-first CLI、`eyecannndy.com` 运镜技法库、`Kling` 官方 PE/Skills 规范与 **M7 反重力 Gemini 5 层反惯性纠偏器**）。
> **核心工程哲学**：
> 1. **AI 中枢化 & 执行脚本化**：「AI 就是你的中枢，你只和它交流，其他东西都从 Agent 出去；能自动、脚本化的绝不手动，**脚本能搞定的绝不交给 Agent**。」
> 2. **「3 + 1」架构升级 → `Skill + CLI + 权威语义数据库`**：普通创意 Skill 敌不过模型惯性，真正有效的是在 Skill 中塞入**教科书级专业指导**并配合可语义检索的权威数据库，采用四部分隔离：**L1（通用流程+无创意教科书，给 Agent 读）→ L2（精确专业术语+展开+短例，用于激活模型参数）→ L3（具体资料库+权威语义检索数据库，默认不主动全量翻读） + `+1` 独立个人“导演风格”审美文档（AI 进场先读，绝不混入前三层）**。
> 3. **双轨分流 + 400K 上下文红线 + 单主创作文档**：核心创作只在单个主对话围绕**一份核心创作文档（故事圣经）**进行（控制在 **400K** 以内，阶段收口主动压缩）；批量工程/检索/核验交给并发 Swarm 或干净子代理。
> 4. **先小成本试错 Gate，再全量放大**：「只赌第一集猎奇验证流量；只抽最难 4 秒试拍验证动作与画风；只用外科手术式局部修改问题段落。」

---

## 一、AI Agent Loop 全景模块拓扑与数据契约（I/O Contracts）

整套系统由 **1 个总控路由（Router）+ 7 大业务/纠偏/进化闭环模块（M1 ~ M7）+ 1 个算力与网络基建底座（M0）** 构成：

```mermaid
flowchart TD
    User(["创作者 (唯一决策与审美把关人)"]) <-->|"自然语言 / HTML审阅页"| Router["总控路由: ouyang-ai-film-router<br/>(项目 AGENTS.md + 状态机调度)"]

    subgraph DataFlywheel["外部反惯性数据飞轮"]
        M1["模块 M1: 外部拉片与反惯性审美库<br/>Skill: ouyang-taste-radar"]
    end

    subgraph ProdPipeline["核心影视生产闭环 (Production Inner Loop)"]
        M2["模块 M2: 风格板(--p)与空间视觉资产<br/>Skill: ouyang-styleboard-previs"]
        M3["模块 M3: 高密度故事流导演与 4s→45s 试拍<br/>Skill: ouyang-story-director"]
        M4["模块 M4: 抽帧律表自检与外科手术精修<br/>Skill: ouyang-frame-qa-surgeon"]
        M5["模块 M5: 代码化动效/MCP成片与顶层素材索引<br/>(Remotion / HyperFrames / ChatCut MCP)"]
    end

    subgraph MetaLoop["自进化与反惯性纠偏闭环 (Anti-Rot & Anti-Inertia Loop)"]
        M6["模块 M6: AB双会话 /learn 与干净子代理盲测<br/>Skill: ouyang-skill-evolver"]
        M7["模块 M7: 反重力/Gemini 5层反惯性纠偏器<br/>Skill: ouyang-anti-inertia-breaker"]
    end

    M0["底座 M0: 多模型路由 + sub2api中转 + R2S/R4S软路由独立IP"]

    Router --> M1
    Router --> M2
    Router --> M3
    M1 ==>|"输出: aesthetic-preferences.md<br/>+ story-seeds.md (打破模型惯性)"| M3
    M1 ==>|"输出: 视觉对标种子"| M2
    M2 ==>|"输出: MJ --p 值 + 单图四宫格首帧<br/>+ Three.js 俯视调度图"| M3
    M3 ==>|"4s 试拍通过后输出 45s 样片"| M4
    M4 -.->|"Gate 未过: 外科手术局部改提示词"| M3
    M4 ==>|"Gate 通过: 写入顶层素材索引"| M5
    M4 -.->|"记录模型跳步/踩坑对话 ID"| M6
    M6 ==>|"无记忆子代理盲测通过后热更新 Skill"| Router
    M0 -.->|"算力/API/防封支撑"| ProdPipeline
```

### 各模块标准输入/输出契约总表

| 模块 ID | 对应可执行 Skill | 标准输入（Input） | 核心外部工具与原始出处 | 标准输出（Output） | 准出质量门禁（Exit Gate） |
| --- | --- | --- | --- | --- | --- |
| **Router** | `ouyang-ai-film-router` | 一句话创作意图或项目目录 | `AGENTS.md` / `/swarm`（多集跨集 `@` 对接） | 项目目录结构 + 阶段调度计划 | 目录含 Git 版本控制与清晰资产分层 |
| **M1** | `ouyang-taste-radar` | 目标平台/赛道关键词 / 作画标签 | [monid-ai/monid](https://github.com/monid-ai/monid)、[sakugabooru.com](https://www.sakugabooru.com/)（内置 `sakugabooru_cli.py`，API-first 按需调用）、[eyecannndy.com](https://eyecannndy.com/)、[yt-dlp](https://github.com/yt-dlp/yt-dlp)、[lite.ego.app](https://lite.ego.app/)、[tingxing.ai](https://tingxing.ai/prompts) | 本地 HTML 看片打标页 / 作画参考片段 → 更新 `aesthetic-preferences.md` 与 `story-seeds.md` | 仅保留带提示词样本；人工点亮“喜欢”并反推出具体原语与术语 |
| **M2** | `ouyang-styleboard-previs` | 1~3 张风格种子图 + 角色/场设文字 | [Pinterest](https://www.pinterest.com/)、Midjourney `--p`、GPT Image 2.6、[Three.js](https://threejs.org/)、[Mirage Tesseract](https://github.com/mirage-hq/Tesseract) | `--p` 风格码 + **单张四宫格总表首帧**（或 `Three.js` 调度图 + 分镜图） | 风格板含 ~15 张高赞同风图；多人透视经代码调度图校验无穿模 |
| **M3** | `ouyang-story-director` | 故事种子 + 首帧图 + `aesthetic-preferences.md` | Gemini Carbon/Neon、[Kling PE/Skills](https://klingai.com/document-api/api/get-started/kling-skills)、[MIT Film Lexicon](https://shea.mit.edu/ramparts/commentaryguides/glossary/filmlexicon.htm)、[百炼指南](https://docs.bailian.console.aliyun.com/zh/model-studio/happywan-video-generation-prompt-guide)、[MiniMax-H3](https://github.com/MiniMax-AI/MiniMax-H3)、[RunningHub](https://www.runninghub.ai) | 四段式高密度故事提示词 → **4s 开头试拍片** → **15s 短段/长片** | **4s 试拍 Gate 必过**；遇 45s 发糊退化先做 **15s vs 45s 对照**，降智改短段衔接 |
| **M4** | `ouyang-frame-qa-surgeon` | 试拍/正片 `.mp4` + 当前提示词 | `build_frame_grid.py`（1fps/12fps 律表）、[mattpocock/skills (`grill-me`)](https://github.com/mattpocock/skills)、[answer-me-with-html](https://github.com/QingYunA/answer-me-with-html) | 抽帧律表拼图 + 问题帧诊断 + **外科手术局部补丁提示词** | 严禁全文重写提示词；仅改动故障时间片与关联引用 |
| **M5** | （集成于 `frame-qa-surgeon` 终段） | 质检通过片段 + 配乐需求 | [Remotion](https://github.com/remotion-dev/remotion)、[HyperFrames](https://github.com/heygen-com/hyperframes)、[ChatCut](https://chatcut.io/)、[剪映 Skills](https://www.capcut.cn/skills?from=nav)、[MusicDL](https://github.com/CharlesPikachu/musicdl) | `asset-index.json`（顶层素材索引）+ 最终渲染成片 `.mp4` | 所有已读素材完成元数据留档索引，支持跨项目秒级检索 |
| **M6** | `ouyang-skill-evolver` | 工作会话 A 的 `Conversation ID` | Antigravity `/learn`、Gemini Carbon (High)（创作型 Skill）、GPT-6.3 Astra（工程 CLI）、[mattpocock/skills (`writing-for-agents`)](https://github.com/mattpocock/skills) | 修订后的 `SKILL.md` 或 `aesthetic-preferences.md` | **改前 Git 备份**；**无记忆干净子代理**连续 One-Shot 一次跑通 |
| **M7** | `ouyang-anti-inertia-breaker` | 跑偏的 Antigravity **对话 ID** + 《故事圣经》 | 跨模型审查（GPT 读取对话 ID 交叉复盘）、Sakugabooru CLI、`eyecannndy.com` | **完整纠偏指导文档**（回喂 Gemini）+ 5 层反惯性自检表 | 跑偏点全部定位、默认套路清零、回喂 Gemini 稳定回归轨道 |

---

## 二、分模块标准作业程序（Step-by-Step SOP）

### SOP-00：工作台与防封基建初始化（对应底座 M0）
- **数据依据**：`#504`, `#1282`, `#1356`, `#1456-#1466`, `#1605`, `#2112-#2134`, `#3753`, `#4644`
- **操作步骤**：
  1. **网络防泄露固化**：家庭/工作室配置独立软路由/旁路由（NanoPi R2S / R4S），开启规则分流 + 防 DNS 泄露插件：海外 AI 服务走独享落地 IP（如 [DMIT](https://www.dmit.io/) 洛杉矶节点），国内平台及 **Midjourney 图片加载走直连**（防 Cloudflare 拦截不显图，`#1611`, `#1696`）。
  2. **订阅与生图网关双吃**：闲置 ChatGPT Plus 账号挂载至本地 [Wei-Shaw/sub2api](https://github.com/Wei-Shaw/sub2api) 暴露 `GPT Image 2.6` 生图/改图接口供全局 Agent 调用，本地同时享用 Codex 拆剧本/修工具额度。
  3. **会话上下文预算（400K 硬红线）与主动压缩纪律**：即便 Codex / Claude 支持 1M 上下文，也应**严格限制在 `400K` 以内**（上下文越大注意力越稀释、且阶梯计费更贵；一件事 400K 内做不完说明需拆分而非硬扛自动压缩）。每当子阶段收口、决策已沉淀进「故事圣经」主文档时，立刻手动压缩或 `/clear`；严禁让 Gemini/AGY 执行 `ssh` 等高敏终端指令以免触发额外安全审查狂掉额度。
  4. **新建影视项目标准开局**：新建项目文件夹 → 初始化 Git 与 `.gitignore` → 创建项目级 `AGENTS.md`，写入六条全局元规则：
     - **`必须使用精确专业术语`（第一条铁律）**：禁止用模糊大白话掩盖摄影、作画、声学科班专有名词，回复时给出精确术语并顺带一句话点明作用，以精准激活大模型参数。
     - **`禁止夸夸 / 客观挑错`**：面对明显穿帮、发糊或平庸产出严禁廉价赞美（“太棒了/哇塞”），必须直言缺陷秒数与根因。
     - **`动手前先读独立《审美与质检标准文档》`**：显式加载 `references/aesthetic-preferences.md` 作为硬性打分标尺，不靠泛泛记忆评判好坏。
     - `遇事不决学名作`：设计镜头、美术与节奏前，优先检索并锚定世界影史/动画史公认名作的具体场次。
     - `先复述目标再执行`：复杂任务前先让 Agent 用大白话复述目标与真正想解决的问题，确认后再动手。
     - `单主创作文档（故事圣经）`：只维护一份核心创作文档持续覆盖更新决策，拒绝碎片化多文档。
  5. **双轨分流原则**：批量工程/检索/核验任务走并发 Swarm 或干净子代理（任务越短越干净 token 越省）；**核心创作（剧本/分镜/导演决策）必须在单个主对话完成**（防无上下文子代理受惯性影响产出「AI 味」）。

---

### SOP-01：全网拉片采集与反惯性脑洞库维护（对应模块 M1）
- **数据依据**：`#1993-#1995`, `#4804-#4818`, `#5116-#5131`, `#5354-#5460`, `#5708-#5710`
- **前置工具**：
  - 全网 API 网关：[monid-ai/monid](https://github.com/monid-ai/monid)（`npm install -g @monid-ai/cli` + 加载 `https://monid.ai/SKILL.md`）
  - 视频下载器：[yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp)
  - 共享登录态浏览器：[lite.ego.app](https://lite.ego.app/)
  - 作画参考检索（免费 API，已封装 `scripts/sakugabooru_cli.py`，**API-first 按需调用，不必盲目全量爬库入库**）：[sakugabooru.com](https://www.sakugabooru.com/) ｜ 运镜与视觉技法 GIF 参考库：[eyecannndy.com](https://eyecannndy.com/) ｜ 成品提示词参考：[tingxing.ai/prompts](https://tingxing.ai/prompts)
- **标准流程**：
  1. **定向采集（只拉带提示词样本 + Sakugabooru 作画 CLI）**：由脚本调用 `/monid` 或 `ego-browser` 抓取 X / 小红书 / 抖音 / 社区分享的 AI 视频贴；**硬过滤条件**：无附带提示词的纯炫技视频直接跳过（省去盲猜成本）；同时抓取爆款视频评论区的高赞神回复存入 `story-seeds.md`。针对 2D 作画技巧参考，直接运行零依赖 `scripts/sakugabooru_cli.py` 按标签检索/下载参考片段扔给 AI 对齐作画术语。
  2. **零看片低成本初筛**：AI **不读取视频流**（仅消耗不到 1% Token，`#5421-#5428`），直接读取抓回的提示词文本，自动执行：① 非中文提示词译为中文；② 打上媒介、画风、技法（如一镜到底/冲击帧/鱼眼）、模型标签；③ 渲染生成本地交互式 HTML 看片打标页。
  3. **人工每日快刷（15–20 分钟 / 100–200 片）**：在本地网页快速浏览样片与对照提示词，对心仪作品点亮“喜欢”并随手写 1 句主观感想（如“18秒切黑白胶片抽空配乐这一下反差极爽”）。
  4. **AI 反推审美偏好页 + 影史对标迁移五步法 + CLI 语义库检索**（资产规模已达 **1,000+ 提示词视频库 + 300+ 本访谈/教材语义库**，不做静态单图展示站）：
     - 每攒够一批“喜欢”样本，让 AI 汇总感想与原提示词的技术参数、节奏曲线（通看拉片 **1fps** 足够，细节段加密至 **0.3s/帧或逐帧 12fps**），并通过 **CLI 语义搜索本地权威术语库**召回精确术语候选，增量更新独立 `references/aesthetic-preferences.md`；
     - **破惯性创意落地标准链路**（破除 AI 味唯一解：禁止 AI 凭空编剧情，必须注入外部变量）：`拉片引入外部变量 → 聊完初步构想后追问 AI「影史上有没有类似形式的片」→ 人工看完参考选定形式 → 追问「放到我们的创意里怎么做」→ 注入个人独立“导演风格”文档定稿`。
     - *版权边界*：原创提示词可随意二创，全网搜集自他人的提示词仅作技法拆解与风格学习，避免直接搬运发布。
- **准出门禁（Gate 1）**：确认新创作任务启动前，已从 `story-seeds.md` 或近期“喜欢”样本中抽取至少 1 个**外部创意变量**（避免让大模型空手凭自身惯性硬想）。

---

### SOP-02：MJ 风格板（`--p`）、四宫格资产与代码空间调度（对应模块 M2）
- **数据依据**：`#989-#1036`, `#1059-#1077`, `#1151-#1188`, `#1802-#1804`, `#1953-#1984`, `#4614-#4618`, `#6170-#6175`
- **前置工具**：[Pinterest](https://www.pinterest.com/) + `/monid`、Midjourney Web（直连）、`GPT Image 2.6` / `Seedream 5.0`、[Three.js](https://threejs.org/)、[MadGeniusPrevis](https://www.madgeniusprevis.com/app) 或 [Mirage Tesseract](https://github.com/mirage-hq/Tesseract)
- **标准流程**：
  1. **种子图获取与原创洗图（可选）**：选定 1~3 张理想画风对标图；若需规避原图版权/构图雷同，执行**色块洗图法**：`用 GPT Image 2.6 将原图抽象为纯色块构图 → 喂给 Midjourney 重新渲染为全新精图`（`#4614-#4618`）。
  2. **15 图建 `--p` 风格板**：让 Agent 通过 `/monid` 在 Pinterest 按英文视觉关键词以图搜图/批量拉取 50~100 张**高点赞率**同类图，生成本地选图页 → 人工精选 **~15 张**上传至 Midjourney 建立 Moodboard 主板获取 `--p` 代码（若人物五官/发丝质感需额外强化，再挑 10~15 张特写建一个副板混挂，`#1162-#1164`）。
     - **核心红线（MJ 极简原则 & 审美偏置避坑 & 禁盲目叠 `--p`）**：拿到 `--p` 板子后，生图提示词**只写主体与动作（有时仅 `--p` + 几个字即可），严禁堆砌大段画风形容词**；避免无意义叠加多个 `--p` 码（虽能出图但会稀释风格权重让模型“迷茫”）；让 Agent 去 MJ 搜图时注意模型自带审美偏置，必要时加显式排除约束（如「明确别找西方人」）。
  3. **角色资产与单图四宫格打包**：
     - **首帧与多画风速切认知**：强提示词本身可实现 **1 秒内切换 2D/3D/真人画风**，参考图往往只需 1 张甚至无需首帧；**即梦「多参」模式实测仍可能强锚定/退回首帧**，多资产镜头仍须保留四宫格/短段兜底设计。
     - 多角色/连续剧集：用 `GPT Image 2.6` 或 `Seedream 5.0` 提取角色正面带肩设定/三视图（若生背面图怪异则留待从生成视频中截帧）。若目标视频模型仅支持单首帧输入，拼合**单张四宫格参考图**（左上：人物三视图；右上：主场景；左下：核心武器/道具；右下：特效/次要角色），在提示词中声明引用并在视频切镜后裁去首帧。
  4. **复杂大场面空间透视兜底 & Three.js 定制基准测试**：若涉及多人走位或极端透视且生图总错位，先让 AI 用 `Three.js` 编写无头代码算出**俯视站位调度图 + 机位视锥图**（或用 [Mirage Tesseract](https://github.com/mirage-hq/Tesseract) 搭极简粗白模），连同文字喂给 Image 2.6 出参考帧。同时可用“随便想个主体让模型用 Three.js 创建”替代常规 SVG「鹈鹕骑车」测试评估新模型能力。

---

### SOP-03：高密度故事流导演提示词与 `4s → 45s` 分级试拍（对应模块 M3）
- **数据依据**：`#686`, `#821-#835`, `#2703`, `#4684`, `#4850`, `#4986`, `#4996-#5002`, `#5069-#5077`, `#5093-#5106`, `#5159`, `#5602-#5607`, `#5622-#5635`, `#6361-#6370`
- **前置工具**：主力撰写模型 **Gemini Carbon (High)** 或 **Neon (xHigh / High)**、参考 [Kling 官方 PE / Skills 文档](https://klingai.com/document-api/api/get-started/kling-skills)、术语源 [MIT Film Lexicon](https://shea.mit.edu/ramparts/commentaryguides/glossary/filmlexicon.htm)、[百炼 CLI](https://docs.bailian.console.aliyun.com/zh/model-studio/happywan-video-generation-prompt-guide) / [即梦 CLI](https://jimeng.jianying.com/ai-tool/install?from_page=system_message&tab=cli) / [RunningHub API](https://www.runninghub.ai)
- **标准流程**：
  1. **多模型分工与防偏起手式（重要纠偏）**：先用主对话结合 SOP-01 外部变量与 CLI 语义库召回的精确术语，沉淀进**单份「故事圣经」主文档**；撰稿主力首选 **`Gemini Carbon (High)`**（创作与镜头语言最强，长思考慢但质量最高）或 **`Gemini Neon (xHigh / High)`**（日常均衡，显式指定具体场地防默认雨夜）。**严禁让 GPT-6.3 Astra 写剧情、写分镜画面或终审缩改打戏提示词**（其过度压缩通病会将布光/前中后景/浅景深细节压成几个字吞掉）。T3 工具更适合工程编排，不适合核心连续创作。
  2. **按「四段式高密度故事流」结构化成稿**（全篇采用正向引导，除“无字幕、无水印”外不列负面禁令）：
     - **①【概要】**：一句话定死片种规格、核心戏剧弧光与首尾闭环（如一镜到底无缝循环或 45s 情绪起承转合）。
     - **②【参考素材绑定 & 整体设定】**：锁定**主体守恒锚点**（角色骨相、服装配件左右方位、PBR/SSS 物理材质或 2D 赛璐璐平涂+后期 `撮影` 逆光/体积光/高光弥散）；锚定 2~3 部名作参照系（如《灵能百分百Ⅱ》协同原画 +《Fate HF》后期撮影）。
     - **③【全局声画统筹】**：直接定义帧级音乐与拟音曲线——何处停乐留白仅留风声/呼吸/金属物理拟音，精确到第几秒刺穿/爆发瞬间何种主奏乐器（如苍凉唢呐+中国大鼓 / 低弦铜管）跨镜炸入，第几秒戛然收声。
     - **④【发生的事（松紧结合故事正文）】**：
       - **紧（必保镜头）**：仅对开场第一眼机位、转折高潮极端机位（如 `14mm 超广角贴地仰拍，左前景虚焦压小天兵银盔作尺度参照`）与终局落幅（如 `85mm 浅景深特写`）用专业术语钉死；
       - **松（交锋过程）**：中间连续过招**不写死分镜切法**，改用高密度**动宾短语**写清动作因果、能力交互与环境物理破坏结果；2D 打戏嵌入作画原语（`常态一拍二、爆发一拍一、打击顿帧一拍三` + `涂抹帧/拉伸变形帧` + `撞击瞬时 1-2 帧纯黑底白线冲击帧` + `板野马戏/中村丰方块`），把具体机位衔接交给 Kling 4.5 等强模型自主发挥。
  3. **模型专属编译与防改写提交**：
     - 投递 H3 预演：先经 [MiniMax-H3 `h3-prompt-writing`](https://github.com/MiniMax-AI/MiniMax-H3) 编译；
     - 投递 Wan 3.0：走**阿里云百炼 CLI 并显式关闭提示词自动改写优化**；
     - 投递 Seedance：先读 [火山方舟官方增强 Skill](https://docs.volcengine.com/docs/ark/ark-document-skills?lang=zh)。
  4. **执行 `4s → 45s` 分级止损 Gate（核心省钱铁律）**：
     - 让 Agent 从全文中**单独抽出技术难度最高的 4 秒**（或 4 秒连切 4 种目标画风），用 `480P` / `H3` 低成本档由脚本自动提交试拍（成本仅几毛钱，`#686`, `#6289-#6290`, `#6364-#6370`）。
     - **Gate 3 判定 & 长时长降智避坑（2026/12/30 晚间复测）**：**4–5 秒探针稳定度显著优于 45 秒直出**。若探针动作肌无力、画风偏离、出现崩坏杂音或**台词念错**（Kling 4.5 短片实测常见痛点，注意平台二创限制趋严，优先做原创）→ 直接回退改写法。**长时长退化排查**：同一套提示词若 **15s 正常而 45s 明显发糊/马赛克**，切勿盲目推翻提示词——先做 **`15s vs 45s` 对照实验**，确认降智后优先切回 **15s 短段生成再拼接 / 首尾帧衔接**；不同平台端在可生成性与水印策略上存在差异，遇拦截可对照官方端验证。

---

### SOP-04：抽帧律表自检、`/grill-me` 复盘与外科手术精修（对应模块 M4 & M5）
- **数据依据**：`#0021-#0026`, `#641-#690`, `#1234`, `#3988-#3993`, `#4024`, `#5245-#5255`, `#5535-#5538`
- **前置工具**：本地抽帧脚本 `build_frame_grid.py`（FFmpeg / Python）、[mattpocock/skills (`grill-me`)](https://github.com/mattpocock/skills)、[QingYunA/answer-me-with-html](https://github.com/QingYunA/answer-me-with-html)、GPT-6.3 Astra（服务端视频缓存）、[HyperFrames](https://github.com/heygen-com/hyperframes) / [Remotion](https://github.com/remotion-dev/remotion) / [ChatCut](https://chatcut.io/)
- **标准流程**：
  0. **质检前置双铁律**：先加载独立《审美与质检标准文档》（`references/aesthetic-preferences.md`）作为硬性打分标尺，并**显式禁止“夸夸 / 捧杀”**，客观挑出瑕疵秒数与根因。
  1. **极低 Token 视觉自检（双模式）**：
     - **通看拉片 / 常规粗检（1fps，~1000 Token）**：运行 `build_frame_grid.py --fps 1` 将全片每秒抽 1 帧合成为单张带时间戳的网格大图喂给 Agent，一次看清全片连贯性与崩坏秒数。
     - **核心细节与打戏律表精检（0.3s/帧 或 12fps）**：对关键细节段按 **0.3s 间隔（`--fps 3.33`）**、或对高速打斗/转场异常的 2~3 秒区间运行 `build_frame_grid.py --fps 12 --start X --duration 3` 生成**日式动画律表拼图**；并同步听审检查对白是否念错。也可在 GPT-6.3 Astra API 环境中单次上传原片利用服务端 100% 缓存核查（但不让其重写提示词）。
  2. **人机共审与 `/grill-me` 根因对齐**：创作者看一遍视频指出不满意秒数，触发 `/grill-me`（或 `/answer-me-with-html`），逼迫自己在 AI 追问下厘清真实诉求；若多次未达预期，附加「顶尖科班专家四问元提示词」（`#1234`）。
  3. **外科手术式修复（严禁全文重生）**：
     - 若属个别错帧：抽帧用 Image 2.6 编辑修好后贴回或作新首尾帧（`#3707`, `#5246-#5248`）；
     - 若属提示词局部失效：下达硬指令**「仅允许外科手术式修改第 X–Y 秒对应段落及其上下文引用锚点，严禁重写其余已验证通过的段落」**（`#641-#643`, `#662-#663`, `#677`），回送 SOP-03 局部重出。
  4. **顶层素材留档索引与代码成片**：
     - 凡经模型读取或质检通过的视频片段，立即将片段路径、时长、景别、动作摘要写入项目顶层 `asset-index.json`（`#3988-#3993`）；
     - 动效包装与字幕交由 [HyperFrames](https://github.com/heygen-com/hyperframes) 或 [Remotion](https://github.com/remotion-dev/remotion) 生成带时间线区块的网页预览；**自动剪辑横向实测表明三大主力模型无本质差距，工程型模型（GPT）搭配剪辑工具既快又稳，工具层面 [ChatCut](https://chatcut.io/) 体验最好用**，可联动 [ChatCut](https://chatcut.io/) / [剪映官方 Skills](https://www.capcut.cn/skills?from=nav) / [DaVinci Resolve MCP](https://github.com/samuelgursky/davinci-resolve-mcp)。**审片补素材闭环**：端到端自动剪辑（如 2 条短片剪成 89s 竖屏成片）后常缺过渡/填充空镜（B-roll），需预留「审片列缺口 → 定向补拍/拉库填充 → 二次精剪」环节。

---

### SOP-05：AB 双会话隔离、`/learn` 沉淀与干净子代理盲测（对应元闭环 M6）
- **数据依据**：`#2415-#2423`, `#2481-#2483`, `#3074`, `#3819-#3824`, `#3841-#3902`, `#3916-#3930`, `#5740-#5777`
- **前置工具**：Antigravity `/learn`、`Gemini Carbon (High)`（创作型 Skill 主笔）、`GPT-6.3 Astra`（工程 CLI 脚本）、内置 `agy-customizations`、[mattpocock/skills (`writing-for-agents`)](https://github.com/mattpocock/skills)
- **标准流程**：
  1. **会话 A（生产隔离区 & 改前必备份）**：全程只做业务出片；发现模型跳步、偷懒或误解时，用 `btw` 旁路随手记下错误点。**血泪防炸铁律（2026/12/30 晚间实测）**：严禁贪额度/贪重置在超长会话 A 中连续携带并反复原地覆盖修改核心 `SKILL.md`（极易把 Skill 改炸！）；每次改动核心 Skill 前**必须先做 Git 提交或快照备份**。
  2. **会话 B（Skill 手术台）**：
     - 在会话 A 右键**复制对话 ID（Conversation ID）**；
     - 新开干净会话 B：**创作型/导演型 Skill 重构首选 `Gemini Carbon (High)`**（防过度压缩吞掉专业知识），**工程 CLI 脚本开发首选 `GPT-6.3 Astra / Codex`**（精炼严谨是工程优势）；先加载官方 `skill-creator` / `agy-customizations` 与优秀官方范例（如 `/imagegen`、`screenwriting-skills`），执行 `/learn <会话A的ID>`；
     - **「3 + 1」升级架构（`Skill + CLI + 权威语义数据库`）与体检清单**：
       1. *是否落实了「3 + 1」物理分层并接入语义检索？*（L1 通用流程+无创意教科书，给 Agent 读 / L2 精确专业术语+展开+短例，用于激活模型参数 / L3 具体资料库+语义检索数据库默认不主动翻读 / **+1 独立个人“导演风格”审美文档且 AI 进场必先读**）；
       2. *是否守住 `400K` 上下文红线、单主创作文档（故事圣经）与双轨分流原则？*（创作在单主对话，工程批量走 Swarm）；
       3. *是否把用户的单次案例原话写死进了通用规则？*（防止过拟合）；
       4. *是否混入了大量“禁止 xxx / 不要 xxx”？*（全部改写为正向目标引导，防大象效应）；
       5. *目录嵌套是否 ≤ 2 层？*（防第 3 层后模型只读前 100 行）；
       6. *入口触发词是否足够简洁（一句话可触发）？*
  3. **会话 C（干净子代理 One-Shot 盲测 Gate）**：
     - 给出标准化测试考题，派发一个**完全无历史上下文的干净子代理**（`invoke_subagent` 或全新空白窗口）仅凭新版 Skill 独立执行；
     - **验收红线**：**必须一次跑通（One-Shot Pass）**，中途不靠人工追问纠偏；连续 3 次回归盲测稳定达标，方可正式定版合入。

---

### SOP-06：解决反重力（Antigravity）/ Gemini 创作惯性的 5 层纠偏法（对应模块 M7）

当提前写好了《故事圣经》，单会话里的 Gemini 仍滑回自身高概率默认套路（「雨夜」「海和鲸鱼」「电影感」千篇一律）时，按 **`ouyang-anti-inertia-breaker`** 的 5 层闭环执行纠偏：

1. **L1 · 跨模型「对话 ID」对抗审校法（2026/12/31 实测突破）**：
   - 将跑偏的 **Antigravity 对话 ID** 交给外部审查/工程型模型（如 GPT）；
   - 让外部模型直接读取该对话，与创作者**交叉复盘与挑刺讨论**跑偏节点与默认套路；
   - 输出一份**完整的针对性纠偏指导文档**，再回喂给 Gemini 执行（实测拉回轨道效果极佳）。
2. **L2 · 源头注入外部变量（禁凭空想）**：强制引入人类原创构思、拉片、Sakugabooru API CLI 或 `eyecannndy.com` 运镜技法 GIF，打破默认分布。
3. **L3 · 精准术语 + 权威语义库激活参数**：按「道（标准概念）→ 法（专业术语）→ 器（专业原语）」+ 300+ 本教材语义检索召回精确术语。
4. **L4 · 显式约束契约**：显式禁止夸夸/捧杀、动手前必读独立《审美与质检标准文档》、复杂任务先用「先别动手，大白话复述目标再执行」起手。
5. **L5 · 上下文卫生与双轨分流**：严格控制在 **400K 以内** + 阶段收口主动压缩/交接；核心创作保持单主对话，批量工程才走 Swarm。
