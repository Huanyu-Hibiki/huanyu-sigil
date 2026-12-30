#!/usr/bin/env python3
from __future__ import annotations

"""Offline, zero-CDN Real-World Digital Battlefield Simulator for huanyu-sigil.

Shows candidate SVGs under Truth-First stress tests plus realistic personal IP &
personal product contexts: WeChat list, X timeline, GitHub profile, Xiaohongshu
card, crowded 15-tab browser bar, macOS Dock, GitHub README (light/dark),
article/screenshot watermark, and CLI terminal banner.
"""

import argparse
import html
import json
import os
import sys
from typing import Any, Dict, List, Optional

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sigil_audit as sa  # noqa: E402
import sigil_core as sc  # noqa: E402


CSS = """
:root{--bg:#f4f3ef;--card:#fff;--ink:#141619;--muted:#656970;--line:#e2e0d9;--accent:#c84b31}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Noto Sans SC",sans-serif;padding:22px}
body.dark{--bg:#0d1014;--card:#151921;--ink:#eceef2;--muted:#8d95a3;--line:#262c36}
body.grey .mark{filter:grayscale(1) contrast(1.06)}
.wrap{max-width:1300px;margin:0 auto}
header{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;padding-bottom:14px;border-bottom:1px solid var(--line);margin-bottom:20px}
header h1{font-size:21px;font-weight:700}
header p{font-size:12px;color:var(--muted)}
.controls{display:flex;gap:8px;flex-wrap:wrap}
button.tgl{border:1px solid var(--line);background:var(--card);color:var(--ink);padding:7px 13px;border-radius:8px;font-size:12px;font-weight:600;cursor:pointer}
button.tgl.active{background:var(--ink);color:var(--bg);border-color:var(--ink)}
h2{font-size:16px;margin:26px 0 12px;display:flex;align-items:center;gap:8px}
h2 small{font-size:11px;font-weight:500;color:var(--muted)}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;position:relative}
.card.rec{border:2px solid var(--ink)}
.pill{display:inline-block;font-size:10px;font-weight:700;padding:2px 8px;border-radius:99px;background:var(--ink);color:var(--bg);letter-spacing:.05em}
.score{font-family:ui-monospace,Menlo,monospace;font-size:11px;padding:2px 8px;border-radius:99px;background:rgba(27,110,63,.12);color:#1b6e3f;font-weight:700}
.score.mid{background:rgba(180,115,0,.15);color:#925b00}
.stage{height:190px;background:#fff;border:1px solid var(--line);border-radius:10px;display:flex;align-items:center;justify-content:center;margin:12px 0}
.ladder{display:flex;align-items:flex-end;gap:14px;margin:10px 0 12px}
.ladder div{display:flex;flex-direction:column;align-items:center;gap:3px;font-size:10px;color:var(--muted)}
.note{font-size:12px;color:var(--muted)}
.stress-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px;margin-top:10px}
.cell{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px;display:flex;flex-direction:column;align-items:center;gap:6px;font-size:11px;color:var(--muted)}
.cell.dk{background:#111317;color:#aeb4bf}
.pix canvas{image-rendering:pixelated;image-rendering:crisp-edges;border:1px solid var(--line)}
.bf-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px}
.bf{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px}
.bf h3{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin-bottom:10px}
/* WeChat */
.wx-row{display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid var(--line)}
.wx-row:last-child{border-bottom:0}
.wx-av{width:42px;height:42px;border-radius:8px;display:flex;align-items:center;justify-content:center;overflow:hidden;flex-shrink:0;font-weight:700;color:#fff;font-size:14px}
.wx-av.me{border:2px solid var(--accent)}
.wx-meta b{font-size:13px;display:block}.wx-meta span{font-size:11px;color:var(--muted)}
/* X Timeline */
.x-row{display:flex;gap:10px;padding:9px 0;border-bottom:1px solid var(--line)}
.x-row:last-child{border-bottom:0}
.x-av{width:38px;height:38px;border-radius:50%;display:flex;align-items:center;justify-content:center;overflow:hidden;flex-shrink:0;color:#fff;font-weight:700;font-size:13px}
.x-body b{font-size:12px}.x-body span{font-size:11px;color:var(--muted)}.x-body p{font-size:12px;margin-top:2px}
/* Tabs */
.tabs-bar{display:flex;gap:3px;background:#dfe2e6;padding:8px 8px 0;border-radius:10px;overflow-x:auto}
.tabs-bar.dk{background:#1c2026}
.btab{min-width:68px;height:30px;border-radius:7px 7px 0 0;background:#cfd3d8;padding:0 8px;display:flex;align-items:center;gap:5px;font-size:10px;color:#444;flex-shrink:0}
.tabs-bar.dk .btab{background:#252b34;color:#a9b1bd}
.btab.me{background:#fff;color:#111;font-weight:700;min-width:118px;box-shadow:0 -1px 4px rgba(0,0,0,.08)}
.tabs-bar.dk .btab.me{background:#0d1117;color:#fff}
.dot{width:12px;height:12px;border-radius:3px;flex-shrink:0}
/* Dock */
.dock{display:inline-flex;align-items:center;gap:10px;background:rgba(255,255,255,.55);border:1px solid var(--line);padding:10px 14px;border-radius:18px;backdrop-filter:blur(8px)}
body.dark .dock{background:rgba(255,255,255,.08)}
.dicon{width:46px;height:46px;border-radius:11px;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:700;font-size:16px;box-shadow:0 4px 10px rgba(0,0,0,.18)}
/* README */
.readme{border-radius:10px;border:1px solid #d0d7de;padding:16px;background:#fff;color:#1f2328}
.readme.dk{background:#0d1117;border-color:#30363d;color:#e6edf3}
.rh{display:flex;align-items:center;gap:10px;font-size:18px;font-weight:700;padding-bottom:10px;border-bottom:1px solid rgba(128,128,128,.25);margin-bottom:8px}
.rlines i{display:block;height:7px;border-radius:4px;background:rgba(128,128,128,.22);margin:6px 0}
/* Watermark */
.shot{border-radius:10px;background:#1a1e24;color:#d6dce5;padding:18px;position:relative;min-height:132px;font:12px/1.6 ui-monospace,Menlo,monospace}
.wm{position:absolute;right:14px;bottom:12px;display:flex;align-items:center;gap:6px;opacity:.72;font-size:11px}
/* CLI */
.cli{border-radius:10px;background:#111317;color:#d6dce5;padding:14px 16px;font:11.5px/1.55 ui-monospace,Menlo,monospace;white-space:pre;overflow-x:auto}
img.inv{filter:brightness(0) invert(1)}
img.blk{filter:brightness(0)}
"""

PIX_JS = """
document.querySelectorAll('canvas[data-src]').forEach(c=>{
  const img=new Image(); const n=+c.dataset.n, k=+c.dataset.k; c.width=n*k; c.height=n*k;
  img.onload=()=>{
    const t=document.createElement('canvas'); t.width=n; t.height=n;
    const x=t.getContext('2d'); x.fillStyle=c.dataset.bg; x.fillRect(0,0,n,n);
    const r=Math.min(n/img.width,n/img.height)*0.88, w=img.width*r, h=img.height*r;
    x.drawImage(img,(n-w)/2,(n-h)/2,w,h);
    const g=c.getContext('2d'); g.imageSmoothingEnabled=false; g.drawImage(t,0,0,n*k,n*k);
  };
  img.src=c.dataset.src;
});
"""


def build_battlefield(
    svg_paths: List[str],
    names: List[str],
    notes: List[str],
    dna: Optional[Dict[str, Any]],
    recommend: int,
    greyscale: bool,
    out_path: str,
) -> str:
    dna = dna or sc.default_dna()
    accent = dna["palette"]["accent"]
    paper = dna["palette"]["paper"]
    brand_name = dna.get("name", "Sigil")
    handle = dna.get("handle", "sigil")
    tagline = dna.get("tagline", "")

    items = []
    for idx, p in enumerate(svg_paths):
        uri = sc.svg_data_uri(p)
        report = sa.audit(p, bg=paper, dark_bg=dna["palette"]["dark_surface"])
        items.append({
            "idx": idx + 1,
            "path": p,
            "uri": uri,
            "name": names[idx] if idx < len(names) else os.path.splitext(os.path.basename(p))[0],
            "note": notes[idx] if idx < len(notes) else "",
            "score": report["score"],
            "fails": sum(1 for f in report["findings"] if f["level"] == "FAIL"),
            "warns": sum(1 for f in report["findings"] if f["level"] == "WARN"),
        })

    rec_item = items[max(0, min(len(items) - 1, recommend - 1))]
    ru = rec_item["uri"]

    cards_html = []
    for it in items:
        rec_cls = " rec" if it["idx"] == rec_item["idx"] else ""
        rec_pill = '<span class="pill">推荐</span>' if it["idx"] == rec_item["idx"] else ""
        sc_cls = "" if it["score"] >= 90 else " mid"
        ladder = "".join(
            f'<div><img class="mark" src="{it["uri"]}" style="width:{sz}px;height:{sz}px" alt=""><span>{sz}px</span></div>'
            for sz in (64, 32, 24, 16)
        )
        cards_html.append(
            f'<div class="card{rec_cls}">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:8px">'
            f'<b>{chr(64+it["idx"])} · {html.escape(it["name"])}</b>'
            f'<div style="display:flex;gap:6px;align-items:center">{rec_pill}'
            f'<span class="score{sc_cls}">{it["score"]}/100 ({it["fails"]}F/{it["warns"]}W)</span></div></div>'
            f'<div class="stage"><img class="mark" src="{it["uri"]}" style="width:136px;height:136px" alt=""></div>'
            f'<div class="ladder">{ladder}</div>'
            f'<p class="note">{html.escape(it["note"])}</p>'
            f'</div>'
        )

    # Stress test for recommended mark
    pix_cells = "".join(
        f'<div class="cell{" dk" if bg=="#111317" else ""} pix">'
        f'<canvas data-src="{ru}" data-n="{n}" data-k="{k}" data-bg="{bg}"></canvas>'
        f'<span>{n}px {"深底" if bg=="#111317" else "浅底"}</span></div>'
        for n, k in ((16, 6), (24, 4), (32, 3), (48, 2))
        for bg in ("#FFFFFF", "#111317")
    )
    treat_cells = (
        f'<div class="cell"><img class="mark blk" src="{ru}" width="64" height="64"><span>纯黑单色</span></div>'
        f'<div class="cell dk"><img class="mark inv" src="{ru}" width="64" height="64"><span>深底反白</span></div>'
        f'<div class="cell"><img class="mark" src="{ru}" width="64" height="64" style="filter:blur(2px)"><span>眯眼模糊</span></div>'
        f'<div class="cell"><img class="mark" src="{ru}" width="64" height="64" style="transform:scaleX(-1)"><span>镜像翻转</span></div>'
        f'<div class="cell"><img class="mark" src="{ru}" width="64" height="64" style="transform:rotate(180deg)"><span>旋转 180°</span></div>'
    )

    # 15-tab browser chrome
    tab_colors = ["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6", "#06b6d4", "#ec4899", "#64748b"]
    def render_tabs(dark: bool) -> str:
        out = []
        for i in range(1, 16):
            if i == 7:
                out.append(
                    f'<div class="btab me"><img class="mark{" inv" if dark else ""}" src="{ru}" width="14" height="14">'
                    f'<span>{html.escape(brand_name)}</span></div>'
                )
            else:
                col = tab_colors[i % len(tab_colors)]
                out.append(f'<div class="btab"><span class="dot" style="background:{col}"></span><span>Tab {i}</span></div>')
        return f'<div class="tabs-bar{" dk" if dark else ""}">{"".join(out)}</div>'

    cli_txt = (
        f"  ▛▀▀▀▀▀▜\n"
        f"  ▌  ◆  ▌   {brand_name.upper()}  v0.1.0\n"
        f"  ▙▄▄▄▄▄▟   {tagline or 'Ready.'}\n\n"
        f"  $ {sc.safe_slug(handle)} --help"
    )

    body_cls = "grey" if greyscale else ""
    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(brand_name)} — 朱白 · huanyu-sigil Battlefield Simulator</title>
<style>:root{{--accent:{accent}}}{CSS}</style>
</head>
<body class="{body_cls}">
<div class="wrap">
  <header>
    <div>
      <h1>{html.escape(brand_name)} · 朱白实景战场压测场</h1>
      <p>零 CDN 纯本地运行 · 先用灰度裸奔模式通过几何与 16px 检验，再切回彩色看真实信息流辨识度</p>
    </div>
    <div class="controls">
      <button class="tgl{" active" if greyscale else ""}" id="btnGrey" onclick="toggleGrey()">灰度裸奔 Gate</button>
      <button class="tgl" id="btnDark" onclick="toggleDark()">暗黑页面预览</button>
    </div>
  </header>

  <h2>1. 候选方向总览 <small>（自动嵌入 sigil_audit.py 得分）</small></h2>
  <div class="cards">{"".join(cards_html)}</div>

  <h2>2. 裸奔压测（主推：{html.escape(rec_item["name"])}） <small>16/24/32/48px 像素化 + 单色 + 反白 + 眯眼 + 翻转</small></h2>
  <div class="stress-grid">{pix_cells}</div>
  <div class="stress-grid">{treat_cells}</div>

  <h2>3. 个人 IP 社交信息流混排压测</h2>
  <div class="bf-grid">
    <div class="bf">
      <h3>微信消息列表（42px 圆角方标）</h3>
      <div class="wx-row"><div class="wx-av" style="background:#3b82f6">A</div><div class="wx-meta"><b>产品交流群</b><span>[3条] 大家觉得这个按钮怎么样</span></div></div>
      <div class="wx-row"><div class="wx-av me" style="background:{paper}"><img class="mark" src="{ru}" width="28" height="28"></div><div class="wx-meta"><b>{html.escape(brand_name)}</b><span>{html.escape(tagline or "新文章已发布：从第一性原理做设计")}</span></div></div>
      <div class="wx-row"><div class="wx-av" style="background:#10b981">K</div><div class="wx-meta"><b>Kira Design</b><span>晚上发你最终稿</span></div></div>
    </div>
    <div class="bf">
      <h3>X / GitHub 圆形头像流（38px 圆形裁切）</h3>
      <div class="x-row"><div class="x-av" style="background:#f59e0b">J</div><div class="x-body"><b>Jason</b> <span>@jason · 2m</span><p>Just shipped a minimal CLI tool for local notes.</p></div></div>
      <div class="x-row"><div class="x-av" style="background:{paper};border:1px solid #d5d5d0"><img class="mark" src="{ru}" width="24" height="24"></div><div class="x-body"><b>{html.escape(brand_name)}</b> <span>@{html.escape(handle)} · now</span><p>{html.escape(tagline or "用更少的元素，建立更清晰的识别。")}</p></div></div>
      <div class="x-row"><div class="x-av" style="background:#8b5cf6">M</div><div class="x-body"><b>Mira</b> <span>@mira · 9m</span><p>Clean typography beats flashy gradients every time.</p></div></div>
    </div>
  </div>

  <h2>4. 个人产品真实数字战场</h2>
  <div class="bf" style="margin-bottom:14px">
    <h3>15 个拥挤浏览器 Tab（#7 号位亮底 & 暗底 16px Favicon 存活测试）</h3>
    {render_tabs(False)}
    <div style="height:10px"></div>
    {render_tabs(True)}
  </div>
  <div class="bf-grid">
    <div class="bf">
      <h3>macOS Dock 栏邻居对比</h3>
      <div class="dock">
        <div class="dicon" style="background:#2563eb">Fi</div>
        <div class="dicon" style="background:#16a34a">Sh</div>
        <div class="dicon" style="background:{accent}"><img class="mark inv" src="{ru}" width="28" height="28"></div>
        <div class="dicon" style="background:#f59e0b">No</div>
        <div class="dicon" style="background:#7c3aed">Ed</div>
      </div>
    </div>
    <div class="bf">
      <h3>GitHub README（亮底 / 暗底）</h3>
      <div class="readme"><div class="rh"><img class="mark" src="{ru}" width="26" height="26"><span>{html.escape(brand_name)}</span></div><div class="rlines"><i style="width:76%"></i><i style="width:52%"></i></div></div>
      <div style="height:8px"></div>
      <div class="readme dk"><div class="rh"><img class="mark inv" src="{ru}" width="26" height="26"><span>{html.escape(brand_name)}</span></div><div class="rlines"><i style="width:76%"></i><i style="width:52%"></i></div></div>
    </div>
    <div class="bf">
      <h3>文章 / 操作截图透明水印角标</h3>
      <div class="shot">
        <div>$ python3 sigil_audit.py master.svg --strict</div>
        <div style="color:#6ee7b7">✔ score 99/100 · 0 FAIL · 0 Slop WARN</div>
        <div class="wm"><img class="mark inv" src="{ru}" width="16" height="16"><span>@{html.escape(handle)}</span></div>
      </div>
    </div>
    <div class="bf">
      <h3>CLI 终端启动 Banner</h3>
      <div class="cli">{html.escape(cli_txt)}</div>
    </div>
  </div>
</div>
<script>
function toggleGrey(){{document.body.classList.toggle('grey');document.getElementById('btnGrey').classList.toggle('active');}}
function toggleDark(){{document.body.classList.toggle('dark');document.getElementById('btnDark').classList.toggle('active');}}
{PIX_JS}
</script>
</body>
</html>
"""
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(page)
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate zero-CDN offline Battlefield Simulator HTML")
    ap.add_argument("svgs", nargs="+", help="1..4 candidate SVG paths")
    ap.add_argument("--names", nargs="*", default=[])
    ap.add_argument("--notes", nargs="*", default=[])
    ap.add_argument("--dna", help="Optional brand-dna.json for palette & naming")
    ap.add_argument("--recommend", type=int, default=1, help="1-based index of recommended mark")
    ap.add_argument("--greyscale", action="store_true", help="Start in Truth-First greyscale mode")
    ap.add_argument("-o", "--out", default="battlefield.html")
    args = ap.parse_args()
    dna = sc.load_dna(args.dna) if args.dna else None
    out = build_battlefield(args.svgs, args.names, args.notes, dna, args.recommend, args.greyscale, args.out)
    print(f"wrote offline Battlefield Simulator -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
