---
name: ouyang-frame-qa-surgeon
description: >-
  模块 M4 & M5：AI 视频抽帧律表视觉自检、/grill-me 需求对齐、外科手术式局部精修、顶层素材留档索引与代码化剪辑成片（Remotion / HyperFrames / ChatCut MCP）Skill。当用户生成了试拍片或正片需要质检崩坏帧、局部修改提示词而不破坏全局、登记已读素材索引，或用代码/MCP 自动剪辑出片时使用。
---

# Ouyang Frame QA & Surgeon（模块 M4 & M5：抽帧律表自检、外科手术精修与代码成片）

本 Skill 实现核心人机质检与后期闭环：
> *“试片完，AI 抽帧拼一张图读进上下文自检，你自己看一遍，进入 `/grill-me` 对齐需求，只做外科手术式局部修改，通过后留档建顶层索引并交代码/MCP 成片。”*

## 0. 质检前置双铁律（禁止夸夸 + 先读标准文档）
1. **显式禁止“夸夸 / 捧杀”**：AI 极易面对明显穿帮或发糊视频给出“太棒了/哇塞”的廉价赞美。质检汇报必须**以客观挑错为唯一目标**，直接列出问题秒数、缺陷类型与可验证改进项。
2. **动手评审前先读《审美与质检标准文档》**：AI 缺乏标准时就会乱夸。启动质检前必须显式加载 `references/aesthetic-preferences.md` 作为硬性打分标尺，不依赖泛泛记忆。

## 1. 极低 Token 视觉抽帧自检（双模式）

避免在不支持服务端缓存的客户端中反复直接上传大体积视频消耗几十 G 流量（`#4024`, `#4256-#4259`）。优先运行内置抽帧拼图脚本：

1. **通看拉片 / 全片快速粗检（1fps，1 秒 1 帧足够，单张仅耗 ~1000 Token）**：
   ```bash
   python scripts/build_frame_grid.py --video sample.mp4 --fps 1 --cols 5 --out qa_overview_1fps.jpg
   ```
   读取生成的 `qa_overview_1fps.jpg`，逐格核查人物一致性、左右方位守恒、肢体穿模及转场断裂秒数。
2. **核心细节段与高速打戏“动画律表”精检（0.3s/帧 或 12fps 逐帧拼图）**：
   定位到关键细节或可疑的 2~3 秒打斗区间后，按 **0.3s/帧（`--fps 3.33`）** 或 **12fps 律表图**加密抽帧检查一拍一/顿帧/冲击帧是否到位：
   ```bash
   # 核心细节段 0.3s 间隔抽帧
   python scripts/build_frame_grid.py --video sample.mp4 --fps 3.33 --start 6.0 --duration 4.0 --cols 5 --out qa_detail_0p3s.jpg
   # 高速打斗 12fps 动画律表
   python scripts/build_frame_grid.py --video sample.mp4 --fps 12 --start 8.0 --duration 2.5 --cols 6 --out qa_timesheet_12fps.jpg
   ```
   - **音频与台词核验**：对包含对白/吟唱的短片（如 Kling 4.5 实测易出现**台词念错**），务必同步人工听审或检查音频转写。
   *(注：在支持服务端文件缓存的 GPT-6.3 Astra / API 环境中，可单次上传视频利用 100% 服务端缓存反复帧级核对并执行工程脚本，但**切勿让 Astra 直接重写/精简创意提示词**。)*

## 2. `/grill-me` 需求对齐与专家四问破局

1. **先复述目标防偏起手式**：在修改前先要求 Agent 执行——*「先别动手。用你自己的话、用大白话复述一遍，你认为我的目标是什么、我真正想解决的问题是什么。看完再执行。」*
2. Agent 汇报自检发现的瑕疵秒数，并结合创作者主观审片意见，通过高密度追问（参照 [mattpocock/skills (`grill-me`)](https://github.com/mattpocock/skills) 或生成可视化 HTML 对齐页 [QingYunA/answer-me-with-html](https://github.com/QingYunA/answer-me-with-html)）确认修改意图。
3. **反复修改仍不对味时的破局元提示词**：
   > *“我想要的是一个更深入的版本，而不是一个更大的版本。在重写之前：（1）请说明该领域的顶尖科班专家会做哪些我没有要求的事情；（2）请列出他们会从哪些最原始的素材入手，而不是我已经整理好的素材；（3）请列出他们会使用的具体方法和工具；（4）除了你我之外，还有什么客观指标可以证明结果是正确的。然后，据此修正方案。”*

## 3. 外科手术式精修铁律（严禁全文重写）
（数据依据：`#641-#643`, `#662-#663`, `#677`, `#3707`, `#5246-#5248`）

- **硬约束**：如果是提示词局部段落导致的问题，**严禁让 AI 重新生成整篇提示词**（全文重写极易引发随机漂移，把原本正常的镜头搞崩）。
- **标准动作**：
  - **长时长降智排查（Kling 4.5 实测红线）**：若 **45s 长视频出现发糊、马赛克观感或明显退化**，切勿急着推翻提示词！先用**完全同一套提示词做 `15s vs 45s` 对照实验**排查平台长时长算力/路由降级；确认降智后改用 **15s 短段生成再拼接 / 首尾帧衔接**。
- **文字层外科手术**：精准定位出错的时间片句子及其前后引用锚点，仅做最小化原地替换（`edit_file` 局部补丁），其余已验证段落一字不动。
  - **画面层帧级替换**：若整条视频95%完美仅单帧崩坏，抽出该帧用 `GPT Image 2.6` 修复后贴回或作为局部重绘参考帧（Wan 3.0 支持 2 秒级局部编辑，`#4529`）。

## 4. 顶层素材留档索引与代码/MCP 自动化成片
（数据依据：`#0019-#0031`, `#3634-#3635`, `#3968-#3993`, `#4056-#4091`）

1. **已读素材必建索引**：质检通过的每条视频或音频，立即运行脚本登记到项目根目录 `asset-index.json`，实现跨场次秒级检索复用：
   ```bash
   python scripts/update_asset_index.py --index asset-index.json --file renders/shot_01.mp4 --tags "近身格斗,冲击帧,夕阳逆光" --summary "凛夺取惯性回旋踢击飞绮罗，09.2s含2帧黑白冲击帧"
   ```
2. **零手动代码剪辑与多端联动路由**：
   - **强视觉动效 / MG 包装 / 科普动画**：优先用 [HeyGen HyperFrames](https://github.com/heygen-com/hyperframes)（内置数百现成动效组件）或 [Remotion](https://github.com/remotion-dev/remotion)（React + SVG + Python 合成音效），在网页预览中标出时间线区块，创作者只需口述“第 X 秒第 Y 区块节奏微调”即可由 AI 改代码重出。
   - **叙事成片 / 口播精剪 / 调色混音**：横向实测三大主力模型做自动剪辑无本质差距，且**工程型模型（GPT）搭配剪辑工具链执行又快又稳**；工具层面 **[ChatCut](https://chatcut.io/) 体验最好用**。支持通过 [ChatCut](https://chatcut.io/) MCP、[剪映（CapCut）官方 Skills](https://www.capcut.cn/skills?from=nav)、[DaVinci Resolve MCP](https://github.com/samuelgursky/davinci-resolve-mcp) 与即梦本地画布联动完成粗剪、花字与成片导出；候选 BGM 可配合 [CharlesPikachu/musicdl](https://github.com/CharlesPikachu/musicdl) 批量拉取初筛。
   - **自动剪辑后置「审片补素材」闭环（2026/12/30 端到端实测）**：自动生成的短片经 AI 剪成完整成片（如 89s 竖屏测试）后，常见短板是**过渡/填充镜头（B-roll）不足**。流程上需预留：**粗剪成片审看 → 列出缺失过渡/情绪空镜清单 → 定向补拍/调用素材库填充 → 二次精剪定稿**。
