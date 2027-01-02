#!/usr/bin/env python3
"""Initialize a standardized AI Film workspace based on Ouyang's Agent Loop SOP."""
import argparse
import json
import os
import subprocess
from datetime import datetime

AGENTS_MD_TEMPLATE = """# {title} — AI Film Workspace Rules (AGENTS.md)

## 核心创作准则
1. **必须使用精确专业术语（第一条铁律）**：回复中涉及任何电影摄影、二维原画律表、三维渲染材质（PBR/SSS）、后期撮影或声学混音的科班概念时，直接给出精确专有名词并顺带用一句话说明其物理/视听作用（禁止用模糊大白话掩盖术语，否则无法精准激活模型参数）。
2. **禁止夸夸 / 客观挑错**：严禁无标准捧杀或廉价赞美（如面对穿帮/发糊仍夸“太棒了”）；评审与复盘时必须直接指出具体瑕疵秒数、问题类型与改进方向。
3. **动手前先读《审美与质检标准文档》**：每次创作、审片或修改前，显式先读 `references/aesthetic-preferences.md`，不依赖泛泛的会话记忆判断“好不好看”。
4. **先分清任务**。探索新方向时从感觉找创作者、制作资料和可看片段，按不同拍法给出选项。改已有稿时先对照最近确认版和本轮允许改动。
5. **先复述目标再执行**：启动复杂创作或重构前，先用自己的话、大白话复述一遍目标与真正想解决的问题，确认后再动手。
6. **单主创作文档（故事圣经）与 400K 预算**：所有核心创作决策统一覆盖更新在一份主创作文档中（拒绝碎片化多文档）；核心创作在单个主对话进行，单会话尽量控制在 400K 以内，阶段收口即主动压缩。
7. **每轮改稿后检查送模文本**。把纠错意见改写成可见动作、机位和声画结果。保留本项目要求的功能开关、剧情限制和已确认构图。画面发平时检查遮挡、焦点和前中后景的明暗关系。
8. **先看已有素材**。按真实入口绑定独立多图，写明人物、质感与场景各自职责。只有单首帧入口且允许时才考虑四宫格。缺证据时才规划小样，例如约 4 秒的高难动作。只在获准的范围内提交。
9. **外科手术式修改 & 改 Skill 先备份**：试片复盘修改提示词时，仅局部替换问题时间窗及关联引用锚点；修改核心 Skill 前先做 Git/快照备份，严禁贪额度在超长会话中原地反复覆盖迭代 Skill。
10. **先粗剪后补拍**。在 `asset-index.json` 记录可用区间和缺陷，待验与通过分开。优先换切点或复用已有条目，确实缺信息才列最小补拍单，接回原时间线复核。
11. **定稿被改写时交 M7 审校**。列出原决定、允许的变化、实际差异和修复点。对话不可读时只依据现有两稿，不推测首次偏离的轮次。

## 目录结构约定
- `references/aesthetic-preferences.md`：独立审美偏好页（日常微调口味只改此文件，不改通用 Skill）
- `references/story-seeds.md`：外部拉片与评论区高赞故事种子库（用于打破大模型默认创意惯性）
- `prompts/`：各场次四段式高密度故事提示词与 4s 试拍切片提示词
- `assets/styleboards/`：风格板、独立人物及场景参考，单帧入口可按需准备四宫格
- `renders/previs_4s/`：4 秒低成本试拍样片与抽帧拼图
- `renders/finals/`：正式成片与代码剪辑工程输出
- `asset-index.json`：顶层素材元数据索引表
"""

STORY_TEMPLATE = """# {title} · 创作主文档

## 当前确认版

记录确认的版本、场次、依据和本轮允许的改动。未确认的方案留在待验证项。

## 需要延续的决定

人物关系、动作与道具、画面方向、光线和声音。标注引用的文件和镜号。

## 本轮修改与复核

| 场次或镜号 | 沿用项 | 本轮变化 | 复核结果 |
| --- | --- | --- | --- |

## 待验证项和下一步

记录未解问题、可复用素材和下一步需要的证据。
"""


PREFS_TEMPLATE = """# 个人审美与质检标准文档（Aesthetic & QC Preferences）

> **强制前置契约**：本文件与通用 Skill 逻辑解耦。AI 每次创作与审片前必须先读本文件，严禁无标准“夸夸/捧杀”。日常审美升级仅更新本页参数。

## 1. 反模型惯性强制外部变量检查
- 禁用无指定场景下的默认“赛博雨夜”（Gemini 常见惯性）与无故插入“深海巨鲸/悬浮海”（GPT/Astra 常见惯性）。
- 禁用无意义的 360 度环绕运镜；机位运动必须服务于力量传递或空间揭示。

## 2. 偏好的二维剧场版动画质感原语
- **作画时基与律表**：24fps 基准；常态叙事一拍二（on twos），高速交锋与爆发一拍一（on ones），重击命中顿帧/持画一拍三（on threes）。
- **形变与爆发**：高速运动穿插涂抹帧（smear frames）、弹性拉伸变形帧、极端透视缩短（拳/足贴镜急剧放大）；最高潮撞击直出 1–2 帧纯黑底白线手绘冲击帧（impact frames）。
- **后期撮影（Compositing）**：明确光源方向的强烈逆光、环境色反射、空气浮尘体积光束、柔和高光弥散（bloom/halation）与瞬时曝光变化，脱离廉价 TV 番平涂感。

## 3. 偏好的声画统筹节奏
- 拒绝全程铺满背景音乐：开场蓄势或极度压迫段优先采用“停乐留白 + 高精度物理拟音”；转折爆发点精准卡帧炸入主奏乐器；终局特写戛然收声留余韵。
"""


def main():
    parser = argparse.ArgumentParser(description="Initialize AI Film Workspace")
    parser.add_argument("--dir", required=True, help="Target workspace directory")
    parser.add_argument("--title", default="AI-Film-Project", help="Project title")
    args = parser.parse_args()

    root = os.path.abspath(args.dir)
    # An existing production may already use a differently named story bible.
    if not os.path.exists(root) or not os.listdir(root):
        os.makedirs(root, exist_ok=True)
        with open(os.path.join(root, "STORY.md"), "x", encoding="utf-8") as f:
            f.write(STORY_TEMPLATE.format(title=args.title))

    subdirs = [
        "references",
        "prompts",
        "assets/styleboards",
        "renders/previs_4s",
        "renders/finals",
    ]
    for sd in subdirs:
        os.makedirs(os.path.join(root, sd), exist_ok=True)

    agents_path = os.path.join(root, "AGENTS.md")
    if not os.path.exists(agents_path):
        with open(agents_path, "w", encoding="utf-8") as f:
            f.write(AGENTS_MD_TEMPLATE.format(title=args.title))

    prefs_path = os.path.join(root, "references", "aesthetic-preferences.md")
    if not os.path.exists(prefs_path):
        with open(prefs_path, "w", encoding="utf-8") as f:
            f.write(PREFS_TEMPLATE)

    seeds_path = os.path.join(root, "references", "story-seeds.md")
    if not os.path.exists(seeds_path):
        with open(seeds_path, "w", encoding="utf-8") as f:
            f.write("# 外部故事种子与拉片脑洞库（Story Seeds）\n\n- 在此记录全网拉片与评论区采集的高反差一句话故事种子。\n")

    index_path = os.path.join(root, "asset-index.json")
    if not os.path.exists(index_path):
        with open(index_path, "w", encoding="utf-8") as f:
            json.dump({"project": args.title, "created_at": datetime.now().isoformat(), "assets": []}, f, ensure_ascii=False, indent=2)

    gitignore_path = os.path.join(root, ".gitignore")
    if not os.path.exists(gitignore_path):
        with open(gitignore_path, "w", encoding="utf-8") as f:
            f.write("renders/**/*.mp4\nrenders/**/*.mov\n__pycache__/\n.DS_Store\nnode_modules/\n")

    if not os.path.exists(os.path.join(root, ".git")):
        try:
            subprocess.run(["git", "init"], cwd=root, check=False, capture_output=True)
        except Exception:
            pass

    print(f"[OK] Workspace initialized at: {root}")


if __name__ == "__main__":
    main()
