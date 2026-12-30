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
4. **遇事不决学名作**：在设计视觉美术、场面调度、作画张力或声画节奏时，优先检索并显式锚定影史/动画史公认名作的具体段落作为参数先导词。
5. **先复述目标再执行**：启动复杂创作或重构前，先用自己的话、大白话复述一遍目标与真正想解决的问题，确认后再动手。
6. **单主创作文档（故事圣经）与 400K 预算**：所有核心创作决策统一覆盖更新在一份主创作文档中（拒绝碎片化多文档）；核心创作在单个主对话进行，单会话尽量控制在 400K 以内，阶段收口即主动压缩。
7. **正向引导优先**：编写送模提示词时直接描述期望呈现的画面与物理结果；除“无字幕、无画面文字、无水印”外，避免堆砌负面禁令引发大象效应。
8. **先 4–5 秒探针、遇降智做 15s vs 45s 对照**：任何长镜头或复杂打戏先抽最难 4–5 秒低成本探针（稳定度显著优于 45s 直出）；若 45s 出现发糊/马赛克而 15s 正常，优先切回 15s 短段生成再拼接；即梦多参仍可能锚定首帧，需保留四宫格/短段兜底。
9. **外科手术式修改 & 改 Skill 先备份**：试片复盘修改提示词时，仅局部替换问题时间窗及关联引用锚点；修改核心 Skill 前先做 Git/快照备份，严禁贪额度在超长会话中原地反复覆盖迭代 Skill。
10. **已读素材必留档 & 自动剪辑补 B-roll**：所有通过质检或由模型读取分析过的音视频/图像素材，必须同步登记至根目录 `asset-index.json`；自动剪辑成片后预留审片补过渡/填充素材（B-roll）闭环。
11. **有《故事圣经》仍跑偏时触发 M7 跨模型审校**：若单会话出现创作惯性/跑偏，将当前 Antigravity **对话 ID** 交给外部审查模型（如 GPT）交叉复盘并产出完整纠偏文档再回喂执行（见 `ouyang-anti-inertia-breaker`）。

## 目录结构约定
- `references/aesthetic-preferences.md`：独立审美偏好页（日常微调口味只改此文件，不改通用 Skill）
- `references/story-seeds.md`：外部拉片与评论区高赞故事种子库（用于打破大模型默认创意惯性）
- `prompts/`：各场次四段式高密度故事提示词与 4s 试拍切片提示词
- `assets/styleboards/`：Midjourney `--p` 风格板记录、角色三视图与单图四宫格首帧
- `renders/previs_4s/`：4 秒低成本试拍样片与抽帧拼图
- `renders/finals/`：正式成片与代码剪辑工程输出
- `asset-index.json`：顶层素材元数据索引表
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
