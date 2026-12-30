---
name: ouyang-story-director
description: >-
  模块 M3：高密度松紧故事流 AI 视频导演提示词与 4s→45s 分级试拍 Skill。当用户需要为 Kling 4.5、Seedance、Wan 3.0 或 MiniMax H3 编写院线级 2D 手绘动画、3D CG 或跨媒介一镜到底视频提示词，设计五层打击感与帧级声画统筹，或规划低成本试拍验证方案时使用。
---

# Ouyang Story Director（模块 M3：高密度故事流导演与分级试拍）

本 Skill 严格遵循「3 + 1」分层升级架构（`Skill + CLI + 权威语义数据库`）：
- **进场先读**：AI 动笔前第一步必须先读取独立《审美与质检标准文档》（导演风格页）[aesthetic-preferences.md](./references/aesthetic-preferences.md)，并显式遵守**「禁止夸夸 / 客观挑错」**原则；若单靠《故事圣经》仍出现创作惯性/跑偏，立即切换调用 **`ouyang-anti-inertia-breaker`（M7）**，用**跨模型「对话 ID」审校法**纠偏后再回喂执行；
- **语义召回术语激活参数**：用户只给大概方向时，先通过语义搜索从本地权威术语库召回精确专业术语候选，再用精确术语激活大模型参数（避免只写模糊大词“电影感”陷入模型惯性）；
- **单主创作文档 & 先复述目标**：核心剧情与导演决策统一在**单个主对话**、围绕**一份核心创作文档（故事圣经）**推进；复杂写作前先用大白话复述确认目标与痛点再落笔；
- **第三层资料库按需调用**：[golden-story-prompts.md](./references/golden-story-prompts.md)（6 篇完整标杆长文）**默认不主动全量翻读**，仅在对齐特定体裁结构或抽查示范时按需查阅。

## 1. 核心导演心法：“道 · 法 · 器”三层结构
（数据依据：`#2028-#2033`, `#3548-#3563`, `#5093-#5106`）

1. **道（节奏与情绪骨架）**：用标准概念词与名作先导词定死全片戏剧张力与情绪曲线（例如“借《阿斯塔特 2》在声势最高处骤然收声的节奏”）。
2. **法（必保机位与空间尺度）**：参考 [MIT Film Lexicon](https://shea.mit.edu/ramparts/commentaryguides/glossary/filmlexicon.htm) 科班术语，仅对**开场第一眼镜头**、**核心高潮极端视角**（如 `14mm 超广角贴地仰拍 + 前景虚焦参照物`）和**终局落幅**（如 `85mm 浅景深特写`）精准锁死焦段、机位与主光源反转。
3. **器（拉爆质感的专业原语）**：用“精准概念词 + 物理细节兜底”（例如写“**血月**”而非“红色的月亮”；写“**板野马戏多重弧线 / 中村丰方块 / 后期撮影逆光弥散 / 次表面散射 SSS**”），每个段落挑 1–2 个高权重专业原语拉满质感。

## 2. 四段式「松紧结合故事流」撰写规范
（数据依据：`#4662`, `#4684`, `#4850`, `#4986`, `#4996-#5002`, `#5066-#5077`, `#5159`, `#5433-#5439`）

对于 Kling 4.5 等具备强导演调度能力的模型，**严禁逐秒硬塞十几栏机械分镜表**（写太细模型会像慢动作回放，写太少变僵尸）。按以下四段输出：

1. **【概要】**：1 段话定死片长规格、媒介画风、核心戏剧冲突与首尾闭环。
2. **【参考素材绑定 & 整体设定】**：
   - 若有首帧图，明确锁定继承自首帧的**主体守恒锚点**（骨相、发色、服饰配件在自身左/右侧与画面左/右侧的对应关系，跨场景或跨媒介变形时锚点始终守恒）；
   - 锚定 2~4 部标杆作品的专项长板（如 A 作的协同原画 + B 作的空间透视 + C 作的后期撮影光影）。
3. **【全局声画统筹】**：
   - 直接在提示词内设计帧级配乐与物理拟音（支持用 `{...}` 标注精确物理音效）；
   - 明确**留白与起乐节点**（如前半段停乐留白仅靠风声与金属摩擦声压迫，第 X 秒刺穿瞬间首次炸入唢呐/大鼓或交响低弦，第 Y 秒切特写戛然停乐）。
   - 结尾固定仅保留极简明确排除项：`全片无字幕、无画面文字、无水印`。
4. **【发生的事 / 故事正文】**：
   - **松紧法则**：必保的关键构图写明焦段与机位（紧）；两人高速交锋对招、连续空间穿梭的过程**不限定死板切镜**，改用短促有力的**动宾短语**写清动作发起、能力物理交互、惯性反馈与环境破坏结果（松），让视频模型自主完成最顺畅的镜头衔接。

## 3. 分级试拍止损门禁（4s Gate → 45s Full）与模型路由
（数据依据：`#686`, `#821-#835`, `#2703`, `#3589-#3592`, `#6289-#6290`, `#6364-#6370`）

生成完整提示词后，**必须同时输出一段【4 秒高难试拍切片提示词】**并提醒执行以下路由：

| 目标方向 | 首选视频模型与通道 | 强制编译/提交规范 |
| --- | --- | --- |
| **2D 剧场版动画 / 跨媒介 / 短段直出** | **Kling 4.5**（RunningHub API / 即梦 / 官方） | 参考 [Kling 官方 PE / Skills 文档](https://klingai.com/document-api/api/get-started/kling-skills)。**4–5s 探针优先（2026/12/30 复测）**：先抽最难的 **4–5 秒开头/高难动作**跑探针（稳定度显著优于 45s 直出；亦支持强提示词 1s 切 2D/3D/真人）。**长时长降智避坑**：同提示词下 **15s 正常而 45s 易明显发糊/退化**；排查时先做 **15s vs 45s 对照实验**，遇降智优先切回 **15s 短段生成再拼接 / 首尾帧衔接**。**多参 & 平台端差异提醒**：即梦「多参」模式仍可能强锚定/退回首帧（需按四宫格/短段兜底）；不同平台端在可生成性与水印策略上存在差异，遇拦截可按合规需求对照官方端验证。另留意短片**台词念错**痛点及平台**二创限制趋严**（优先做原创）。 |
| **低成本 2D 动画一致性验证** | **Wan 3.0**（**必须走阿里云百炼 CLI**） | 先读 [百炼官方提示词指南](https://docs.bailian.console.aliyun.com/zh/model-studio/happywan-video-generation-prompt-guide)，**必须在百炼 CLI 中关闭“提示词自动优化”**（切勿在即梦网页调 Wan 3.0，会被强改提示词变廉价番）。 |
| **真人实拍 / 重工业 3D CG** | **Seedance 2.5** 或 **Kling 4.5** | 调 Seedance 前先读 [火山方舟官方增强 Skill](https://docs.volcengine.com/docs/ark/ark-document-skills?lang=zh)；抽卡时若听到异常水流杂音立即废片重抽。 |
| **1 毛钱极速走位动态预演** | **MiniMax H3**（[RunningHub 海外站](https://www.runninghub.ai) ≥3 并发） | 先用官方 [MiniMax-AI/MiniMax-H3 (`h3-prompt-writing`)](https://github.com/MiniMax-AI/MiniMax-H3) 编译后再通过 API 批量提交。 |

## 模型撰稿红线与自检清单（输出前必核）
- **主力撰稿模型**：优先 **`Gemini Carbon (High)`**（创作与镜头语言最强，长思考慢但质量最高）或 **`Gemini Neon (xHigh / High)`**（日常均衡；显式指定场景防默认雨夜）。**严禁使用 `GPT-6.3 Astra` 撰稿或精简剧情/分镜提示词**（其过度压缩通病会吞掉布光、前中后景与浅景深细节）。
- [ ] 是否已先用精确专业术语（而非模糊大白话）激活参数，并剔除模型默认惯性意象（雨夜、大海巨鲸、无意义环绕镜头）？
- [ ] 是否注入了外部创作变量（原创构思/拉片拆解/影史参考），避免让 AI 凭空编奇葩设定？
- [ ] 是否做到了全篇正向视觉与物理结果引导，没有堆砌“不要/禁止”负面句式？
- [ ] 2D 动作戏是否已嵌入律表切换（一拍二/一拍一/顿帧一拍三）、形变帧、冲击帧与后期 `撮影` 光影？
- [ ] 若参考了作画效果，是否已通过 `sakugabooru_cli.py` 对齐了精确作画技巧/原画/作品术语？
- [ ] 是否明确区分了短段（15s）与长段（45s）路由风险，并附带 **4 秒最难开头试拍提示词**（有对白时标明核验台词发音）？
- [ ] 自审与汇报是否做到**客观挑错、严禁“夸夸”捧杀**？

## 原始信息源出处
- **Kling 官方 PE / Skills 文档**：https://klingai.com/document-api/api/get-started/kling-skills
- **Sakugabooru 免费 API 动画作画库（配合 `ouyang-taste-radar/scripts/sakugabooru_cli.py`）**：https://www.sakugabooru.com/
- **Eyecannndy 影视运镜与视觉技法参考库**：https://eyecannndy.com/
- **MIT 电影视听词典**：https://shea.mit.edu/ramparts/commentaryguides/glossary/filmlexicon.htm
- **阿里云百炼视频提示词官方指南**：https://docs.bailian.console.aliyun.com/zh/model-studio/happywan-video-generation-prompt-guide
- **火山方舟 Ark 官方文档 Skills**：https://docs.volcengine.com/docs/ark/ark-document-skills?lang=zh
- **MiniMax H3 官方 `h3-prompt-writing`**：https://github.com/MiniMax-AI/MiniMax-H3
- **即梦官方 CLI 与短剧 Skill**：https://jimeng.jianying.com/ai-tool/install?from_page=system_message&tab=cli ｜ https://bytedance.larkoffice.com/wiki/FVTwwm0bGiishxkKOoScdHR2nsg
- **Tingxing.ai 成品提示词参考库**：https://tingxing.ai/prompts
