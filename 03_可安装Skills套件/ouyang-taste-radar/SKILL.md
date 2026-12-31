---
name: ouyang-taste-radar
description: 欧阳 M1。用户用感觉描述想拍的效果、找创作者访谈或制作经验、换一批参考、用 Sakugabooru 找作画、收集 AI 样片提示词、制作本地看片看板或整理个人偏好时使用。
---

# Ouyang Taste Radar（模块 M1：外部拉片与反惯性审美库）

本 Skill 用于向创作闭环持续注入**外部真实人类脑洞变量**（破除 AI 创作「AI 味」的唯一解：禁止让 AI 凭空编剧情，必须注入原创构思、拉片拆解或参考优秀作品），根治大模型自由发散时的严重概率坍缩（如默认雨夜、默认大海巨鲸、默认环绕镜头）。

> **资产规模与演进原则（2026/12/30 晚间更新）**：先搭 **`Skill + CLI + 权威语义数据库`**（沉淀访谈、教科书、权威教学 300+ 本书的语义检索库），再持续扩充带提示词拉片视频库（已达 **1,000+ 个视频**）。**API-first 按需调用原则**：凡是有免费开放 API 的站点（如 Sakugabooru），**直接封装轻量 CLI 按需检索即可，不必为了防失效盲目全量下载入库**。不单独搭建 MJ 静态单图展示站（整理维护成本高于视频）。

## 核心执行闭环（SOP）

### 先听用户描述，再选查找方式

- **找拍法**。保留用户的说法，把它转成一个可观察的问题。例如“笑得有点勉强”可以看嘴角先动、眼神迟到，也可以看笑容在对方转身后才消失。由助手选检索词，用户无需知道标签、片名或导演。
- **查一手资料**。从相近场次和主创署名找原画师、导演或剪辑师的访谈、分镜解说、制作记录，再用下方 CLI 找画面。标清原始链接或片名与场次、实际查到的做法、可迁移的一点。没有可信访谈时说明未查到，只写已看见的动作。标签可作线索，不能证明创作者意图。
- **给用户选**。用少量做法明显不同的候选说明“看哪一处、怎么放进本片、可能牺牲什么”。收到“换一批”时保留目标和已认可部分，记下上一批被否定的原因，换表演、信息揭示顺序或声画关系并排除已看帖子。原因不明时先给差异大的方向。选定后再提炼术语，交 M2 或 M3。
- **还原生成配方**走第 1 步。**作画检索**直接走第 1.5 步。仅修已确认内容时先对照定稿，按 M7 处理。

### 第 1 步：只抓“带提示词”样本与评论区故事种子
1. 优先通过全网 API 网关 `/monid`（[monid-ai/monid](https://github.com/monid-ai/monid)）或共享登录态浏览器 `ego-browser`（[lite.ego.app](https://lite.ego.app/)）检索 X、小红书、抖音及提示词社区（如 [tingxing.ai/prompts](https://tingxing.ai/prompts)）。
2. **硬过滤红线**（数据依据：`#5388`, `#5421-#5428`）：
   - **没有附带提示词的视频直接跳过**，不浪费算力盲猜；
   - 初筛阶段 **AI 不读取视频画面**，仅读取附带的提示词文本进行低成本处理（消耗不足 1% Token）；
   - 若发现高互动视频，同步采集其评论区高赞神回复，提炼为“一句话猎奇故事种子”追加至 `references/story-seeds.md`（数据依据：`#1993-#1995`）。
3. 需要离线保存样片时，调用确定性脚本 `yt-dlp`（[yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp)）批量落盘。

### 第 1.5 步：用 Sakugabooru 查作画参考

用 [sakugabooru_cli.py](scripts/sakugabooru_cli.py) 读取[公开 API](https://www.sakugabooru.com/help/api)。只需 Python 3.10+ 标准库，免登录、免密钥。从当前项目运行，输出留在项目中。以下 PowerShell 示例按默认安装目录定位脚本，其他安装方式以本文件所在目录为准。

```powershell
$tools = "$HOME/.agents/skills/ouyang-taste-radar/scripts"
python "$tools/sakugabooru_cli.py" aliases
python "$tools/sakugabooru_cli.py" tags --name impact --limit 5
python "$tools/sakugabooru_cli.py" search --tags "冲击帧 rating:s order:score" --limit 5 --out sakuga_hits.json
python "$tools/sakugabooru_cli.py" show --id 165486 --json
python "$tools/build_taste_board_html.py" --input sakuga_hits.json --output sakuga_board.html
```

- 先选最能说明动作的词。例如“欲言又止时手怎么动”从 `角色表演`（`character_acting`）查起。中文仅支持 `aliases` 所列的完整词，其他概念先用 `tags --name` 试英文片段，再用返回的站内拼写查。多个标签用空格分开，保留 `-标签`、`rating:s` 和 `order:score` 等站内语法。没有结果时减少附加条件。
- `tags` 和 `search` 支持 `--page`、`--limit`（1–100）。`--json` 输出到终端，`--out` 写 UTF-8 文件。看板直接读 `search` 数组或 `show` 单条结果，无需补写 AI 提示词。
- 先给少量候选、技法标签和 `post_url`。只看过元数据就标为待看片，作者、镜头动作和具体帧数按原帖与实际画面核对。站内标签不能当原始生成提示词。
- 仅在需要且有权保存时执行 `python "$tools/sakugabooru_cli.py" download --id 165486 --out-dir references/sakuga_clips`，将编号换成选中的帖子。每次只取一条，校验文件并保留同名 JSON，覆盖已有文件需显式加 `--force`。遇到限流先停下，稍后再试。

### 权威摄影运镜与视觉技法参考库
- **[eyecannndy.com](https://eyecannndy.com/)**：免费影视摄影运镜与视觉技法循环参考库（收录 Dolly Zoom、Snorricam、Speed Ramp、Split Diopter 等数百种镜头、转场与特效）。构思转场或极端机位时，先查阅精确英文技法词再注入提示词。

### 第 2 步：文本翻译、四维打标与生成本地 HTML 看片看板
对于第 1 步采集的带提示词样片，由 AI 根据提示词文本补齐以下字段：
- `prompt_zh`：若原提示词为英文/日文，精准译为中文（保留作画/摄影专有原语）；
- `paradigm`：归入四类做法之一（① 极简概念/单首帧脑补流；② 松紧结合高密度故事流；③ 秒级时序多媒介一镜到底流；④ 精确技术参数作画流）；
- `tags`：媒介类型、核心技法（如 `一拍一`、`冲击帧`、`鱼眼畸变`、`停乐留白`）、生成模型。

随后运行内置脚本一键生成可交互过滤、点亮“喜欢”与填写感想的本地 HTML 看片台：
```bash
python scripts/build_taste_board_html.py --input samples.json --output taste_board.html
```

### 第 3 步：人工打标感想 → 影史对标迁移五步法 → 反推审美偏好页
1. 创作者在 `taste_board.html` 快速刷片，对看中的片子点亮 **♥ 喜欢** 并写下直觉感想（哪怕只有几个字，如“第 9 秒切黑白冲击帧太爽”、“配乐在最高潮突然静音很有压迫感”），导出标记 JSON。
2. **影史对标迁移五步法（破模型惯性实战标准流）**：
   - ① **拉片引入外部变量**：从外部样片/脑洞库选定触发点；
   - ② **追问影史参照**：与 AI 聊完初步构想后，追问*「影史上有没有类似表现形式的经典影片？」*让 AI 先给参考；
   - ③ **人工审美筛选**：创作者看完参考确认想要的表现形式；
   - ④ **形式迁移落地**：反问 AI*「如果是这种影史形式，套用到我们当前的创意里应该怎么做？」*；
   - ⑤ **注入独立导演风格**：读取并融合个人独立维护的 `aesthetic-preferences.md` 定稿。
3. Agent 读取创作者标记为“喜欢”的子集（**抽帧拉片参数**：通看拉片 **1 秒 1 帧 / 1fps** 足够；仅对核心/细节爆发段加密至 **0.3s/帧或逐帧 12fps 律表**，并绘制节奏曲线），同时通过 **CLI 语义搜索本地权威术语数据库**召回精确专业术语候选（如「瞬步残影留一两帧」「打击顿帧」），用精准术语激活大模型参数。最终**仅增量更新至项目的 `references/aesthetic-preferences.md`**，绝不污染其他通用 Skill 主文件。
   *(版权红线：原创提示词可自由二创，但全网搜集自他人的提示词仅作拆解学习，避免直接搬运商用。)*

## 原始工具与信息源出处
- **Monid API 网关与 Skills**：https://github.com/monid-ai/monid ｜ https://github.com/monid-ai/skills ｜ https://monid.ai/SKILL.md
- **ego-lite 共享自动化浏览器**：https://lite.ego.app/
- **yt-dlp 视频下载器**：https://github.com/yt-dlp/yt-dlp
- **SmartSearch 候选批量检索筛选**：https://github.com/konbakuyomu/smartsearch
- **Sakugabooru 免费 API 作画标签库（已内置 `scripts/sakugabooru_cli.py`）**：https://www.sakugabooru.com/
- **Eyecannndy 影视运镜与视觉技法参考库**：https://eyecannndy.com/
- **Tingxing.ai 实战拉片提示词库**：https://tingxing.ai/prompts
