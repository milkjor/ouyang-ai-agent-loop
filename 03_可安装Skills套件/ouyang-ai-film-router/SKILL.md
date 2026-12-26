---
name: ouyang-ai-film-router
description: >-
  AI 影视与动画创作总控路由 Skill（源自欧阳同学 4,612 条清洗实证语料）。当用户希望开启 AI 短片/番剧/漫剧/MG 动画项目、不确定该调用哪个创作模块、需要初始化项目 AGENTS.md 规范，或需要协调“拉片脑洞→风格板预演→高密度故事提示词→4s试拍→抽帧律表自检→代码成片→Skill沉淀”全链路 Agent Loop 时使用。
---

# Ouyang AI Film Router（AI 影视创作总控路由）

本 Skill 是模块化 AI 影视 Agent Loop 的**顶层调度中枢**。核心原则：
1. **AI 进场先读“个人导演风格文档”**（数据依据：`id=160584-#160587`）：任何创作会话开启时，第一步必须先读取独立维护的 `references/aesthetic-preferences.md`（即“导演风格”说明书）。
2. **「3 + 1」渐进式分层架构**（数据依据：`id=160597-#160605`, `160618`）：
   - **第一层**：通用流程 + 教科书级影视/动画指导（不含具体创意）；
   - **第二层**：专业术语 + 展开解释 + 短例；
   - **第三层**：具体参考资料库（**默认不让 AI 主动翻读**，仅按需精准检索）；
   - **独立层（+1）**：个人审美 / 导演风格文档，独立维护不混入前三层。
3. **AI 中枢化 & 执行脚本化**：确定性投递与下载交给脚本，减少人工操作。

## 1. 模块路由决策表（按当前阶段按需激活子 Skill）

收到任务后，先判断当前所处环节并读取对应子 Skill，不要一次性加载全部参考文件：

| 当前任务阶段 | 路由目标 Skill | 核心交付物与准出门禁（Gate） |
| --- | --- | --- |
| **0. 新建项目 / 初始化目录** | 本 Skill 内置 `scripts/init_film_workspace.py` | 初始化 Git、`AGENTS.md`、`asset-index.json`、独立 `aesthetic-preferences.md` |
| **1. 缺创意 / 防模型惯性 / 拉片打标** | `ouyang-taste-radar` | 过滤纯带提示词样片 → 生成 HTML 打标看板 → 提取外部变量写入脑洞库与审美偏好页 |
| **2. 定画风 / 锁人设 / 算复杂空间站位** | `ouyang-styleboard-previs` | Pinterest 15 图建 MJ `--p` 风格板 + 单图四宫格资产首帧 / `Three.js` 俯视调度图 |
| **3. 写视频提示词 / 4s→45s 分级试拍** | `ouyang-story-director` | 「概要+守恒锚点+声画统筹+松紧故事正文」提示词 → **必过 4 秒最难片段试拍 Gate** 后再出 45 秒 |
| **4. 样片质检 / 局部修崩坏 / 代码剪辑成片** | `ouyang-frame-qa-surgeon` | `1fps/12fps` 抽帧律表自检 + `/grill-me` 对齐 + **外科手术局部改词** + 顶层素材索引与代码成片 |
| **5. 流程踩坑复盘 / 升级沉淀 Skill** | `ouyang-skill-evolver` | **AB 双会话物理隔离**（传对话 ID 跑 `/learn`）+ 无记忆干净子代理 One-Shot 回归盲测 |

## 2. 新项目一键初始化步骤

当用户新建短片或漫剧目录时（数据依据：`#1605`, `#2014`, `#3988-#3993`）：

1. 运行初始化脚本生成标准工程骨架：
   ```bash
   python scripts/init_film_workspace.py --dir "<项目目录路径>" --title "<项目名称>"
   ```
2. 该脚本自动写入项目级 `AGENTS.md` 两条全局激活准则：
   - **遇事不决学名作**：构思分镜、美术与节奏时，主动检索并锚定世界影史/动画史经典场次作为先导激活词。
   - **科班术语随堂标注**：每次交互涉及摄影、作画、剪辑、声学科班概念时，顺带用一句话点明专有名词与物理作用。

## 3. 多智能体协同与上下文防呆纪律

- **三档代理分流**（数据依据：`#3819-#3839`）：
  1. **干净子代理（Clean Subagent）**：主对话写完关键剧本或提示词后，派发无历史包袱的干净子代理独立审阅，排除 90% 上下文腐烂导致的漏项。
  2. **旁路核查（`btw`）**：对主对话某步决策存疑且无需回传上下文时，旁路快速查证。
  3. **蜂群看板（`/swarm`）**：多集连续番剧剧本创作时开启，本集子代理完成后直接 `@` 上一集子代理核对人物状态与伏笔连续性。
- **多模型优势互补路由**（数据依据：`#3318-#3331`, `#4236-#4262`, `#4984`, `#5740`, `#6342-#6353`）：
  - **写视频提示词主力**：优先 `Gemini Neon (High)`（文字优雅可读，注意显式给定场景防默认“雨夜”）或 `Gemini Carbon`（重度科班知识注入）。
  - **写/改 Skill 与服务端缓存拉片**：优先 `GPT-6.3 Astra / Codex (High)`（极度精炼、严守工具，但勿让其删改打戏提示词，且需指定意象防默认“大海与巨鲸”）。
  - **早期脑洞碰撞与搓原型脚本**：`Claude Opus 5.5`（交互快，但必须配干净子代理防跳步）。

## 4. 原始信息源与工具链出处

- **编剧三层渐进式架构参考**：[jtydhr88/screenwriting-skills](https://github.com/jtydhr88/screenwriting-skills)
- **需求对齐与软件工程四步链（`grill-me` → `to-spec` → `to-tickets` → `implement`）**：[mattpocock/skills](https://github.com/mattpocock/skills)
- **多智能体编排参考**：[code-yeongyu/oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent) ｜ [pingdotgg/t3code](https://github.com/pingdotgg/t3code)
- **订阅转生图 API 中转网关**：[Wei-Shaw/sub2api](https://github.com/Wei-Shaw/sub2api)
