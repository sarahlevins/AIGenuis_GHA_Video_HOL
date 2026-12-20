"""Show a silent shot preview or the verified delivery beside its exact storyboard."""
import argparse
from html import escape
import json
from pathlib import Path
import subprocess
from urllib.parse import quote

ROOT = Path.cwd()
if __package__:
    from .render import composition, validate_plan, verify_render
else:
    from render import composition, validate_plan, verify_render


LABELS = {
    "en": ("Draft storyboard", "Reviewed storyboard", "Time", "Shot", "Voice", "Delivery metadata",
           "Silent programmed animation. Select a time to see that shot. Request changes, approve or cancel in chat.", "Play", "Pause"),
    "zh-CN": ("分镜草稿", "已审核的分镜脚本", "时间", "镜头", "旁白", "成片信息",
              "程序动画无声预览。选择时间查看镜头。在聊天中提出修改意见、批准或取消。", "播放", "暂停"),
    "zh-TW": ("分鏡草稿", "已核准的分鏡腳本", "時間", "鏡頭", "旁白", "成品資訊",
              "程式動畫無聲預覽。選取時間查看鏡頭。在對話中提出修改意見、核准或取消。", "播放", "暫停"),
}


def build(plan_path, media=None):
    plan = validate_plan(json.loads(plan_path.read_text(encoding="utf-8")))
    lang = plan["lang"]
    name = f"{plan['project']}.{lang}"
    draft, reviewed, time, shot, voice, details, notice, play, pause = LABELS[lang]
    folder = plan_path.parent
    if not folder.resolve().is_relative_to((ROOT / "work").resolve()):
        raise ValueError("Save the storyboard under work/ before previewing it.")
    animation = ""
    if media is not None:
        verify_render(plan, media)
        metadata = escape((media / f"{name}.json").read_text(encoding="utf-8"), quote=False)
        base = quote((media / name).resolve().relative_to(folder.resolve()).as_posix())
        player = f'<video controls playsinline poster="{base}.jpg" src="{base}.mp4"></video>'
        extra = f"""<p><a href="{base}.mp4">MP4</a> · <a href="{base}.srt">SRT</a> ·
<a href="{base}.vtt">VTT</a></p><h2>{details}</h2><pre>{metadata}</pre>"""
        page = folder / "delivery.html"
    else:
        preview = folder / "preview"
        preview.mkdir(exist_ok=True)
        composition(plan, preview)
        markup = (preview / "index.html").read_text(encoding="utf-8")
        frame, scripts = markup[markup.index("<style>"):].split("<script>", 1)
        plan_js = scripts.split("</script>", 1)[0]
        player_js = (preview / "assets/player.js").read_text(encoding="utf-8")
        animation = f"""<script>
const screenRoot = document.querySelector('#screen').attachShadow({{mode:'open'}});
screenRoot.append(document.querySelector('template').content.cloneNode(true));
{plan_js}
(function(document) {{ {player_js} }})(screenRoot);
</script>"""
        player = f"""<div class="preview"><div class="portrait"><div id="screen"></div></div>
<template>{frame}</template>
<button id="play" disabled>{play}</button></div>"""
        extra = f'<p class="studio-notice">{notice}</p>'
        page = preview / "shots.html"
    rows = "".join(
        f'<tr><td><button data-time="{i*5}">{i*5:02}–{(i+1)*5:02}s</button></td>'
        f'<td>{escape(scene["title"])}<small>{escape(scene["caption"])}</small></td>'
        f'<td>{escape(scene["narration"])}</td></tr>'
        for i, scene in enumerate(plan["scenes"])
    )
    css = (ROOT / "docs/assets/site.css").read_text(encoding="utf-8").removeprefix('@import url("./fonts.css");')
    page.write_text(f"""<!doctype html><html lang="{lang}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(name)} · {reviewed if media else draft}</title>
<style>{css}
.preview,video{{width:100%;max-width:300px;justify-self:center;text-align:center}}
.portrait,video{{width:100%;aspect-ratio:9/16;overflow:hidden}}
#play{{padding:10px 24px;margin-top:8px;border:1px solid var(--line)}}
#screen{{position:relative;width:540px;height:960px;transform-origin:top left;background:#030a18;color:#eef6f4;font-family:LabSans,Arial,sans-serif}}
.inspect-panel td{{overflow-wrap:anywhere;font-size:14px}}
small{{display:block;color:var(--muted);margin-top:4px}}
button{{background:none;border:0;color:var(--mint);padding:0;cursor:pointer;white-space:nowrap}}
tr.active{{background:#173242}}.inspect-panel a{{color:var(--mint);text-decoration:underline}}
@media(max-width:960px){{.studio-grid{{grid-template-columns:28% minmax(0,1fr);gap:12px}}.inspect-panel{{padding:12px}}}}
@media(max-width:650px){{.studio-grid{{grid-template-columns:1fr}}.preview,video{{max-width:210px}}}}
@media(max-width:540px){{.inspect-panel{{padding:8px}}.inspect-panel td,.inspect-panel th{{padding:5px;font-size:12px}}}}
</style>
<header class="nav"><div class="wrap"><span class="brand">MOONSHOT / LAB</span>
<span class="label">9:16 · 30s</span></div></header>
<main class="wrap studio"><div class="studio-heading"><h1>{escape(name)} / {escape(folder.name)}</h1></div>
<div class="studio-grid">{player}<section class="inspect-panel">
<h2>{reviewed if media else draft}</h2>
<table><thead><tr><th>{time}</th><th>{shot}</th><th>{voice}</th></tr></thead>
<tbody>{rows}</tbody></table>{extra}</section></div></main>{animation}
<script>
const frame = document.querySelector('#screen');
const video = document.querySelector('video');
const rows = document.querySelectorAll('tbody tr');
function highlight(t) {{
  rows.forEach((row,i) => row.classList.toggle('active', i === Math.min(5,Math.floor(t/5))));
}}
let position = 0, tick;
function seek(t) {{
  position = t;
  if (frame) window.renderAt(t);
  else video.currentTime = t;
  highlight(t);
}}
if (frame) {{
  new ResizeObserver(() => frame.style.transform = `scale(${{frame.parentNode.clientWidth/540}})`).observe(frame.parentNode);
  const control = document.querySelector('#play');
  function stop() {{
    cancelAnimationFrame(tick);
    tick = null;
    control.textContent = '{play}';
  }}
  control.onclick = () => {{
    if (tick) return stop();
    control.textContent = '{pause}';
    const start = performance.now() - (position >= 29.99 ? 0 : position * 1000);
    function advance(now) {{
      seek(Math.max(0, Math.min(29.99, (now-start)/1000)));
      if (position >= 29.99) return stop();
      tick = requestAnimationFrame(advance);
    }}
    tick = requestAnimationFrame(advance);
  }};
  window.addEventListener('load', () => {{
    seek(0.5);
    control.disabled = false;
    document.querySelectorAll('[data-time]').forEach(b => b.onclick = () => {{
      stop();
      seek(Number(b.dataset.time)+2.5);
    }});
  }});
}} else {{
  video.addEventListener('timeupdate', () => highlight(video.currentTime));
  document.querySelectorAll('[data-time]').forEach(b => b.onclick = () => seek(Number(b.dataset.time)));
}}
</script></html>""", encoding="utf-8")
    return page.resolve().as_uri()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--media", type=Path)
    args = parser.parse_args()
    try:
        print(build(args.plan, args.media))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
