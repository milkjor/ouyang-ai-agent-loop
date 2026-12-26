#!/usr/bin/env python3
"""Generate a local interactive HTML Taste & Prompt Review Board (zero server dependency).
Input JSON format: list of dicts with keys:
  id, title, video_url (or local path), prompt_raw, prompt_zh, model, paradigm, tags (list[str]), views (optional)
Users can filter by tag/paradigm, toggle Favorite, write freeform impressions, and export liked JSON for AI distillation.
"""
import argparse
import json
import os

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<title>AI 视频拉片打标与反惯性审美台</title>
<style>
  :root { --bg:#0f1115; --card:#181b22; --border:#2a2f3a; --text:#e6e9ef; --muted:#9aa3b2; --accent:#4ade80; --heart:#f43f5e; }
  * { box-sizing:border-box; }
  body { margin:0; padding:24px; background:var(--bg); color:var(--text); font-family:system-ui,-apple-system,sans-serif; }
  header { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; margin-bottom:20px; padding-bottom:16px; border-bottom:1px solid var(--border); }
  h1 { margin:0; font-size:20px; }
  .controls { display:flex; gap:10px; flex-wrap:wrap; align-items:center; }
  input, select, button, textarea { background:var(--card); color:var(--text); border:1px solid var(--border); border-radius:8px; padding:8px 12px; font-size:13px; }
  button { cursor:pointer; font-weight:600; }
  button.primary { background:var(--accent); color:#09110c; border:none; }
  .grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(420px, 1fr)); gap:16px; }
  .card { background:var(--card); border:1px solid var(--border); border-radius:12px; padding:16px; display:flex; flex-direction:column; gap:10px; }
  .card.liked { border-color:var(--heart); }
  .meta { display:flex; justify-content:space-between; align-items:center; font-size:12px; color:var(--muted); }
  .tags { display:flex; flex-wrap:wrap; gap:6px; }
  .tag { background:#232834; padding:2px 8px; border-radius:999px; font-size:11px; color:#cbd5e1; }
  video { width:100%; max-height:240px; border-radius:8px; background:#000; }
  pre { margin:0; white-space:pre-wrap; word-break:break-word; background:#111318; padding:10px; border-radius:8px; font-size:12px; max-height:170px; overflow:auto; line-height:1.5; }
  textarea { width:100%; min-height:54px; resize:vertical; }
  .like-btn.active { color:var(--heart); border-color:var(--heart); }
</style>
</head>
<body>
<header>
  <div>
    <h1>AI 拉片打标与审美偏好反推台</h1>
    <div style="font-size:12px;color:var(--muted);margin-top:4px;">只拉带提示词样本 · 直觉写感想 · 导出喜欢片单供 AI 反推偏好页</div>
  </div>
  <div class="controls">
    <input id="q" type="text" placeholder="搜索关键词 / 原语 / 标签..." oninput="render()" />
    <select id="onlyLiked" onchange="render()">
      <option value="all">全部样本</option>
      <option value="liked">仅看已喜欢 (♥)</option>
    </select>
    <button class="primary" onclick="exportAnnotations()">导出打标感想 JSON</button>
  </div>
</header>
<div id="stats" style="margin-bottom:12px;font-size:13px;color:var(--muted);"></div>
<div id="grid" class="grid"></div>
<script>
const ITEMS = __DATA_JSON__;
const STORAGE_KEY = "ouyang_taste_radar_v1";
let state = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");

function saveState() { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }
function toggleLike(id) {
  state[id] = state[id] || { liked: false, note: "" };
  state[id].liked = !state[id].liked;
  saveState(); render();
}
function updateNote(id, val) {
  state[id] = state[id] || { liked: false, note: "" };
  state[id].note = val;
  saveState();
}
function exportAnnotations() {
  const out = ITEMS.map(it => ({ ...it, ...(state[it.id] || { liked:false, note:"" }) }))
                   .filter(it => it.liked || (it.note && it.note.trim().length > 0));
  const blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "liked_taste_annotations.json";
  a.click();
}
function render() {
  const q = document.getElementById("q").value.toLowerCase();
  const mode = document.getElementById("onlyLiked").value;
  const filtered = ITEMS.filter(it => {
    const st = state[it.id] || {};
    if (mode === "liked" && !st.liked) return false;
    const hay = [it.title, it.prompt_zh, it.prompt_raw, it.model, it.paradigm, ...(it.tags||[]), st.note||""].join(" ").toLowerCase();
    return !q || hay.includes(q);
  });
  const likedCnt = ITEMS.filter(it => (state[it.id]||{}).liked).length;
  document.getElementById("stats").textContent = `当前显示 ${filtered.length} / 总计 ${ITEMS.length} 条 · 已点亮喜欢 ${likedCnt} 条`;
  const grid = document.getElementById("grid");
  grid.innerHTML = filtered.map(it => {
    const st = state[it.id] || { liked:false, note:"" };
    const mediaHtml = it.video_url ? `<video src="${it.video_url}" controls preload="metadata"></video>` : "";
    const tagsHtml = (it.tags || []).map(t => `<span class="tag">${t}</span>`).join("");
    return `<div class="card ${st.liked ? 'liked' : ''}">
      <div class="meta">
        <span><b>${it.title || it.id}</b> · ${it.model || 'Unknown'} · ${it.paradigm || ''}</span>
        <button class="like-btn ${st.liked ? 'active' : ''}" onclick="toggleLike('${it.id}')">${st.liked ? '♥ 已喜欢' : '♡ 喜欢'}</button>
      </div>
      ${mediaHtml}
      <div class="tags">${tagsHtml}</div>
      <pre>${(it.prompt_zh || it.prompt_raw || '').replace(/</g,'&lt;')}</pre>
      <textarea placeholder="写一句直觉感想（如：第9秒切黑白冲击帧很炸 / 留白拟音高级）..." oninput="updateNote('${it.id}', this.value)">${(st.note||'').replace(/</g,'&lt;')}</textarea>
    </div>`;
  }).join("");
}
render();
</script>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description="Build interactive HTML Taste Review Board")
    parser.add_argument("--input", required=True, help="Path to JSON file of prompt-attached video items")
    parser.add_argument("--output", default="taste_board.html", help="Output HTML path")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        items = json.load(f)
    for i, it in enumerate(items, 1):
        it.setdefault("id", f"sample_{i:04d}")

    html = HTML_TEMPLATE.replace("__DATA_JSON__", json.dumps(items, ensure_ascii=False))
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[OK] Built interactive taste board ({len(items)} items): {os.path.abspath(args.output)}")


if __name__ == "__main__":
    main()
