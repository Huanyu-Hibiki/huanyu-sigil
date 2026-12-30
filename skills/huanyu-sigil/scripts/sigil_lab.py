#!/usr/bin/env python3
from __future__ import annotations

"""Offline, zero-CDN interactive parametric Logo Lab (HTML generator)."""

import argparse
import html
import json
import os
import sys
from typing import Any, Dict, List

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sigil_core as sc  # noqa: E402


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__PAGE_TITLE__ — 朱白 · huanyu-sigil Logo Lab</title>
<style>
:root{--bg:#f4f3ef;--card:#ffffff;--ink:#141619;--muted:#64686f;--line:#e2e0d9;--accent:#c84b31}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Noto Sans SC",sans-serif;padding:20px}
.shell{max-width:1240px;margin:0 auto}
header{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;margin-bottom:18px;padding-bottom:14px;border-bottom:1px solid var(--line)}
header h1{font-size:20px;font-weight:700;letter-spacing:-0.01em}
header p{font-size:12px;color:var(--muted)}
.tabs{display:flex;flex-wrap:wrap;gap:8px}
.tab{border:1px solid var(--line);background:var(--card);color:var(--ink);padding:7px 14px;border-radius:8px;cursor:pointer;font-size:13px;font-weight:600}
.tab.active{background:var(--ink);color:#fff;border-color:var(--ink)}
.grid{display:grid;grid-template-columns:1.35fr 0.95fr;gap:18px;align-items:start}
@media(max-width:920px){.grid{grid-template-columns:1fr}}
.panel{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px}
.stage-bar{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:14px}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden}
.seg button{border:0;background:transparent;padding:6px 11px;font-size:12px;cursor:pointer;color:var(--muted);font-weight:600}
.seg button.active{background:var(--ink);color:#fff}
.stage{height:380px;border-radius:12px;border:1px solid var(--line);display:flex;align-items:center;justify-content:center;position:relative;transition:background .2s}
.stage.grey svg{filter:grayscale(1) contrast(1.05)}
.stage svg{width:248px;height:248px;display:block}
.badge{position:absolute;left:14px;bottom:12px;font-size:11px;padding:3px 9px;border-radius:99px;background:rgba(20,22,25,.08);color:#333;font-family:ui-monospace,Menlo,monospace}
.strip{display:flex;flex-wrap:wrap;gap:16px;align-items:flex-end;margin-top:16px;padding-top:16px;border-top:1px solid var(--line)}
.mini{display:flex;flex-direction:column;align-items:center;gap:6px;font-size:11px;color:var(--muted)}
.mini .box{display:flex;align-items:center;justify-content:center;border:1px solid var(--line);border-radius:8px;background:#fff;overflow:hidden}
.mini .box.circle{border-radius:50%}
.mini .box.squircle{border-radius:22.5%}
.ctrl{margin-bottom:14px}
.ctrl label{display:flex;justify-content:space-between;font-size:12px;font-weight:600;margin-bottom:5px}
.ctrl label span{color:var(--muted);font-family:ui-monospace,Menlo,monospace}
input[type=range]{width:100%;accent-color:var(--ink)}
select{width:100%;padding:7px 10px;border:1px solid var(--line);border-radius:8px;background:#fff;color:var(--ink);font-size:13px}
.row2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.colors{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:6px}
.cp{display:flex;flex-direction:column;gap:4px;font-size:11px;color:var(--muted)}
.cp input[type=color]{width:100%;height:32px;border:1px solid var(--line);border-radius:6px;background:none;cursor:pointer;padding:1px}
.wcag{margin-top:10px;padding:10px 12px;border-radius:8px;background:#f7f7f5;border:1px solid var(--line);font-size:12px;font-family:ui-monospace,Menlo,monospace;display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between}
.pass{color:#1b6e3f;font-weight:700}.warn{color:#b03a2e;font-weight:700}
.actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}
.btn{flex:1;min-width:150px;padding:10px 14px;border-radius:9px;border:1px solid var(--ink);background:var(--ink);color:#fff;font-size:13px;font-weight:600;cursor:pointer}
.btn.sec{background:#fff;color:var(--ink)}
.toast{font-size:12px;color:#1b6e3f;margin-top:8px;min-height:18px}
pre.dna{margin-top:14px;background:#141619;color:#e6e8eb;padding:12px;border-radius:10px;font:11px/1.45 ui-monospace,Menlo,monospace;max-height:190px;overflow:auto}
</style>
</head>
<body>
<div class="shell">
  <header>
    <div>
      <h1>朱白 · huanyu-sigil 离线交互调参工作台</h1>
      <p>零 CDN 纯本地运行 · 调整参数后可一键下载干净静态 SVG 或复制 brand-dna.json 回传编译全平台触点</p>
    </div>
    <div class="tabs" id="tabs"></div>
  </header>

  <div class="grid">
    <section class="panel">
      <div class="stage-bar">
        <div class="seg" id="lodSeg">
          <button data-lod="hero">Hero</button>
          <button data-lod="standard" class="active">Standard</button>
          <button data-lod="micro">Micro 16px</button>
        </div>
        <div class="seg" id="surfSeg">
          <button data-surf="grey">Truth 灰度</button>
          <button data-surf="light" class="active">Paper 浅底</button>
          <button data-surf="dark">Dark 深底</button>
          <button data-surf="tile">Accent 色底</button>
        </div>
      </div>
      <div class="stage" id="stage">
        <div id="heroMount"></div>
        <div class="badge" id="stageBadge">modern-seal · standard</div>
      </div>
      <div class="strip" id="strip"></div>
    </section>

    <aside class="panel">
      <div class="row2 ctrl">
        <div>
          <label>原型 Archetype</label>
          <select id="archetype">
            <option value="modern-seal">modern-seal（现代印章）</option>
            <option value="slit-monogram">slit-monogram（切缝字母）</option>
            <option value="folded-ribbon">folded-ribbon（折叠纸带）</option>
            <option value="portal-frame">portal-frame（建筑框景）</option>
            <option value="interlock-link">interlock-link（咬合双钩）</option>
            <option value="keystone-stack">keystone-stack（错落拱心石）</option>
            <option value="character-badge">character-badge（极简小角色）</option>
            <option value="custom-svg">custom-svg（自定义矢量）</option>
          </select>
        </div>
        <div id="variantWrap">
          <label id="variantLabel">子结构</label>
          <select id="variantSelect"></select>
        </div>
      </div>
      <div class="ctrl" id="subWrap" style="display:none">
        <label id="subLabel">变体</label>
        <select id="subSelect"></select>
      </div>

      <div class="ctrl">
        <label>圆角张力 Corner Tension <span id="vCorner">0.22</span></label>
        <input id="corner" type="range" min="0" max="0.44" step="0.01">
      </div>
      <div class="ctrl">
        <label>笔画重量 Stroke Weight <span id="vStroke">0.090</span></label>
        <input id="stroke" type="range" min="0.055" max="0.16" step="0.005">
      </div>
      <div class="ctrl">
        <label>留白呼吸 Gap <span id="vGap">0.060</span></label>
        <input id="gap" type="range" min="0.04" max="0.13" step="0.005">
      </div>
      <div class="ctrl">
        <label>光学重心偏移 Optical Offset Y <span id="vOff">-0.010</span></label>
        <input id="offsetY" type="range" min="-0.06" max="0.06" step="0.005">
      </div>

      <div class="ctrl">
        <label>色彩基因 Palette</label>
        <div class="colors">
          <div class="cp"><span>Ink 主墨</span><input type="color" id="cInk"></div>
          <div class="cp"><span>Accent 强调</span><input type="color" id="cAccent"></div>
          <div class="cp"><span>Paper 浅底</span><input type="color" id="cPaper"></div>
          <div class="cp"><span>Dark 深底</span><input type="color" id="cDark"></div>
        </div>
        <div class="wcag" id="wcagBox"></div>
      </div>

      <div class="actions">
        <button class="btn" id="btnDownload">下载干净静态 SVG</button>
        <button class="btn sec" id="btnCopy">复制更新后 DNA JSON</button>
      </div>
      <div class="toast" id="toast"></div>
      <pre class="dna" id="dnaOut"></pre>
    </aside>
  </div>
</div>

<script>
const SPECS = __SPECS_JSON__;
let activeIdx = 0;
let lod = "standard";
let surf = "light";
const CANVAS = 256;

const f = (v) => {
  const r = Math.round(v * 100) / 100;
  return Math.abs(r) < 1e-9 ? "0" : String(r);
};
function rrect(x, y, w, h, r, ccw = false) {
  r = Math.max(0, Math.min(r, w / 2, h / 2));
  if (r <= 0.1) {
    return ccw
      ? `M${f(x)} ${f(y)} V${f(y+h)} H${f(x+w)} V${f(y)} Z`
      : `M${f(x)} ${f(y)} H${f(x+w)} V${f(y+h)} H${f(x)} Z`;
  }
  if (!ccw) {
    return `M${f(x+r)} ${f(y)} H${f(x+w-r)} A${f(r)} ${f(r)} 0 0 1 ${f(x+w)} ${f(y+r)} V${f(y+h-r)} A${f(r)} ${f(r)} 0 0 1 ${f(x+w-r)} ${f(y+h)} H${f(x+r)} A${f(r)} ${f(r)} 0 0 1 ${f(x)} ${f(y+h-r)} V${f(y+r)} A${f(r)} ${f(r)} 0 0 1 ${f(x+r)} ${f(y)} Z`;
  }
  return `M${f(x+r)} ${f(y)} A${f(r)} ${f(r)} 0 0 0 ${f(x)} ${f(y+r)} V${f(y+h-r)} A${f(r)} ${f(r)} 0 0 0 ${f(x+r)} ${f(y+h)} H${f(x+w-r)} A${f(r)} ${f(r)} 0 0 0 ${f(x+w)} ${f(y+h-r)} V${f(y+r)} A${f(r)} ${f(r)} 0 0 0 ${f(x+w-r)} ${f(y)} Z`;
}
function circleD(cx, cy, r, ccw = false) {
  const sw = ccw ? 0 : 1;
  return `M${f(cx-r)} ${f(cy)} A${f(r)} ${f(r)} 0 1 ${sw} ${f(cx+r)} ${f(cy)} A${f(r)} ${f(r)} 0 1 ${sw} ${f(cx-r)} ${f(cy)} Z`;
}
function polyD(pts) {
  return `M${f(pts[0][0])} ${f(pts[0][1])} ` + pts.slice(1).map(p => `L${f(p[0])} ${f(p[1])}`).join(" ") + " Z";
}
function lodParams(p, mode) {
  const c = Math.max(0, Math.min(0.45, +p.corner_ratio || 0.22));
  const s = Math.max(0.055, Math.min(0.18, +p.stroke_ratio || 0.09));
  const g = Math.max(0.04, Math.min(0.14, +p.gap_ratio || 0.06));
  const oy = Math.max(-0.08, Math.min(0.08, +p.optical_offset_y || 0));
  if (mode === "micro") return { corner: Math.min(0.42, c * 1.05), stroke: Math.min(0.19, s * 1.2), gap: Math.min(0.15, g * 1.25), oy: oy * 0.5 };
  if (mode === "hero") return { corner: c, stroke: Math.max(0.05, s * 0.96), gap: Math.max(0.038, g * 0.96), oy };
  return { corner: c, stroke: s, gap: g, oy };
}
function sealMotif(motif, ix, iy, iw, ih, t, g) {
  const cx = ix + iw / 2, cy = iy + ih / 2;
  t = Math.max(14, Math.min(t, iw * 0.34));
  g = Math.max(10, Math.min(g, iw * 0.24));
  if (motif === "grid-cut") {
    const cw = (iw - g) / 2, ch = (ih - g) / 2;
    return [rrect(ix, iy, cw, ch, 4) + " " + rrect(ix+cw+g, iy, cw, ch, 4) + " " + rrect(ix, iy+ch+g, cw, ch, 4), rrect(ix+cw+g, iy+ch+g, cw, ch, Math.min(cw, ch)*0.45)];
  }
  if (motif === "monogram-h") {
    const by = cy - t * 0.44;
    return [rrect(ix, iy, t, ih, 3) + " " + rrect(ix+iw-t, iy, t, ih, 3), rrect(ix+t-0.5, by, iw-2*t+1, t*0.88, 2)];
  }
  if (motif === "twin-pillars") {
    const pw = (iw - g) / 2;
    return [rrect(ix, iy, pw, ih, 4), rrect(ix+pw+g, iy+ih*0.26, pw, ih*0.74, 4)];
  }
  if (motif === "cross-slit") {
    const th = ih * 0.34, mw = Math.max(12, iw - 2*t*1.15 - 2*g*0.7);
    return [rrect(ix, iy, iw, th, 4) + " " + rrect(ix, iy+th+g, t*1.15, ih-th-g, 4) + " " + rrect(ix+iw-t*1.15, iy+th+g, t*1.15, ih-th-g, 4), rrect(cx-mw/2, iy+th+g+(ih-th-g-mw)/2, mw, mw, mw/2)];
  }
  const ar = iw / 2, sy = iy + ar, ir = Math.max(10, ar - t);
  const gate = `M${f(ix)} ${f(iy+ih)} V${f(sy)} A${f(ar)} ${f(ar)} 0 0 1 ${f(ix+iw)} ${f(sy)} V${f(iy+ih)} H${f(ix+iw-t)} V${f(sy)} A${f(ir)} ${f(ir)} 0 0 0 ${f(ix+t)} ${f(sy)} V${f(iy+ih)} Z`;
  const dr = Math.max(7, Math.min(ir * 0.52, t * 0.72));
  return [gate, circleD(cx, iy + ih - dr - 2, dr)];
}
function buildElems(spec, mode) {
  const lp = lodParams(spec.params, mode);
  const ink = spec.palette.ink, acc = spec.palette.accent;
  const a = spec.archetype;
  if (a === "custom-svg" && spec._custom_inner) return [spec._custom_inner.replace(/currentColor/g, ink)];
  if (a === "modern-seal") {
    const size = 196, x0 = 30, y0 = 30, ft = Math.round(size * Math.max(0.085, lp.stroke * 1.15) * 100) / 100;
    const or = Math.round(size * lp.corner * 100) / 100, ir = Math.max(4, or - ft * 0.68);
    const pad = ft + (mode === "micro" ? 16 : 18), ix = x0 + pad, iy = y0 + pad, iw = size - 2*pad, ih = size - 2*pad;
    const [pd, ad] = sealMotif(spec.params.motif || "arch-gate", ix, iy, iw, ih, ft * 0.92, size * lp.gap);
    if ((spec.params.seal_style || "yang") === "yin") {
      const out = [`<path fill="${acc}" fill-rule="evenodd" d="${rrect(x0,y0,size,size,or)} ${pd} ${ad}"/>`];
      if (mode === "hero") out.push(`<path fill="${ink}" d="${rrect(x0+size-30,y0+size-8,30,8,4)}"/>`);
      return out;
    }
    const out = [`<path fill="${acc}" fill-rule="evenodd" d="${rrect(x0,y0,size,size,or)} ${rrect(x0+ft,y0+ft,size-2*ft,size-2*ft,ir,true)}"/>`];
    if (mode === "micro") out.push(`<path fill="${ink}" d="${pd} ${ad}"/>`);
    else { out.push(`<path fill="${ink}" d="${pd}"/>`, `<path fill="${acc}" d="${ad}"/>`); if (mode === "hero") out.push(`<path fill="${ink}" d="${circleD(x0+size-22,y0+22,6)}"/>`); }
    return out;
  }
  if (a === "portal-frame") {
    const size = 192, x0 = 32, y0 = 32, t = Math.max(24, Math.min(42, size * lp.stroke * 1.65)), r = size * lp.corner, ir = Math.max(4, r - t*0.6);
    const openH = size * (spec.params.opening_ratio || 0.36), rt = Math.max(y0+r+8, y0+size-openH-t*0.35);
    const portal = `M${f(x0+r)} ${f(y0)} H${f(x0+size-r)} A${f(r)} ${f(r)} 0 0 1 ${f(x0+size)} ${f(y0+r)} V${f(rt)} H${f(x0+size-t)} V${f(y0+t+ir)} A${f(ir)} ${f(ir)} 0 0 0 ${f(x0+size-t-ir)} ${f(y0+t)} H${f(x0+t+ir)} A${f(ir)} ${f(ir)} 0 0 0 ${f(x0+t)} ${f(y0+t+ir)} V${f(y0+size-t-ir)} A${f(ir)} ${f(ir)} 0 0 0 ${f(x0+t+ir)} ${f(y0+size-t)} H${f(x0+size-r)} V${f(y0+size)} H${f(x0+r)} A${f(r)} ${f(r)} 0 0 1 ${f(x0)} ${f(y0+size-r)} V${f(y0+r)} A${f(r)} ${f(r)} 0 0 1 ${f(x0+r)} ${f(y0)} Z`;
    const pw = Math.max(24, t*1.05), ph = (size-2*t)*0.66;
    const px = Math.max(x0+t+14, Math.min(x0+size-t-pw-6, 128 + (spec.params.inner_offset || 0.06)*size - pw/2));
    const py = 128 - ph/2 + 4;
    const out = [`<path fill="${ink}" d="${portal}"/>`, `<path fill="${acc}" d="${rrect(px,py,pw,ph,Math.min(12,pw*lp.corner*1.4))}"/>`];
    if (mode === "hero") out.push(`<path fill="${acc}" d="${circleD(x0+size-t/2,y0+size-t*0.5,8)}"/>`);
    return out;
  }
  if (a === "folded-ribbon") {
    const ang = +spec.params.fold_angle || 30, slope = Math.tan(ang * Math.PI / 180);
    const halfSpan = 80, gap = Math.max(12, Math.min(22, CANVAS*lp.gap*0.85)), band = Math.max(40, Math.min(62, CANVAS*lp.stroke*2.1));
    const midX = 128, lx0 = midX - gap*0.5 - halfSpan, lx1 = midX - gap*0.5, rx0 = midX + gap*0.5, rx1 = midX + gap*0.5 + halfSpan;
    const yt = 86, yd = halfSpan * slope;
    const p1 = [[lx0,yt+yd],[lx1,yt],[lx1,yt+band],[lx0,yt+yd+band]];
    const p2 = [[rx0,yt],[rx1,yt+yd],[rx1,yt+yd+band],[rx0,yt+band]];
    const bh = Math.max(24, band*0.58), by = Math.min(224-bh, yt+yd+band+gap*0.75), miter = bh / Math.tan(Math.PI/3);
    const p3 = [[lx0,by],[rx1-miter,by],[rx1,by+bh],[lx0,by+bh]];
    const out = [`<path fill="${ink}" d="${polyD(p1)}"/>`, `<path fill="${acc}" d="${polyD(p2)}"/>`];
    if (mode !== "micro") out.push(`<path fill="${ink}" d="${polyD(p3)}"/>`);
    if (mode === "hero") out.push(`<path fill="${acc}" d="${circleD(midX,yt-16,7)}"/>`);
    return out;
  }
  if (a === "keystone-stack") {
    const n = mode === "micro" ? 2 : ((+spec.params.slab_count || 3) <= 2 ? 2 : 3);
    const step = (+spec.params.step_offset || 0.08) * 180, gap = Math.max(14, Math.min(26, CANVAS*lp.gap*1.15));
    const total = 164, sh = (total - gap*(n-1))/n, r = Math.max(6, Math.min(sh*0.48, sh*lp.corner*1.5)), ys = (CANVAS-total)/2;
    if (n === 2) return [`<path fill="${acc}" d="${rrect(40+step,ys,122,sh,r)}"/>`, `<path fill="${ink}" d="${rrect(40,ys+sh+gap,176,sh,r)}"/>`];
    const ws = [112, 152, 176], os = [step*1.4, step*0.5, 0];
    const out = [0,1,2].map(i => `<path fill="${i===0?acc:ink}" d="${rrect(40+os[i],ys+i*(sh+gap),ws[i],sh,r)}"/>`);
    if (mode === "hero") out.push(`<path fill="${acc}" d="${circleD(40+os[0]+ws[0]+24,ys+sh/2,10)}"/>`);
    return out;
  }
  if (a === "interlock-link") {
    const w = Math.max(24, Math.min(40, CANVAS*lp.stroke*1.45)), gap = Math.max(12, Math.min(24, CANVAS*lp.gap*0.85));
    const r = Math.max(12, Math.min(50, 38*(0.65+lp.corner))), ir = Math.max(6, r-w);
    const hook = (cx, cy, flip) => {
      const hw = 74, hh = 62, ox = cx-hw, oy = cy-hh;
      if (!flip) return `M${f(ox+r)} ${f(oy)} H${f(ox+hw*2-r)} A${f(r)} ${f(r)} 0 0 1 ${f(ox+hw*2)} ${f(oy+r)} V${f(oy+hh+12)} H${f(ox+hw*2-w)} V${f(oy+r)} A${f(ir)} ${f(ir)} 0 0 0 ${f(ox+hw*2-w-ir)} ${f(oy+w)} H${f(ox+w)} V${f(oy+hh*1.35)} H${f(ox)} V${f(oy+r)} A${f(r)} ${f(r)} 0 0 1 ${f(ox+r)} ${f(oy)} Z`;
      return `M${f(ox)} ${f(oy+hh*0.65)} H${f(ox+w)} V${f(oy+hh*2-r)} A${f(ir)} ${f(ir)} 0 0 0 ${f(ox+w+ir)} ${f(oy+hh*2-w)} H${f(ox+hw*2-w)} V${f(oy+hh-12)} H${f(ox+hw*2)} V${f(oy+hh*2-r)} A${f(r)} ${f(r)} 0 0 1 ${f(ox+hw*2-r)} ${f(oy+hh*2)} H${f(ox+r)} A${f(r)} ${f(r)} 0 0 1 ${f(ox)} ${f(oy+hh*2-r)} Z`;
    };
    const sh = gap*0.55 + 14;
    const out = [`<path fill="${ink}" d="${hook(128-sh*0.6,128-sh,false)}"/>`, `<path fill="${acc}" d="${hook(128+sh*0.6,128+sh,true)}"/>`];
    if (mode === "hero") out.push(`<path fill="${ink}" d="${circleD(128,128,Math.max(7,gap*0.42))}"/>`);
    return out;
  }
  if (a === "character-badge") {
    const ear = spec.params.ear_style || "cat", expr = spec.params.expression || "calm", es = +spec.params.eye_scale || 1;
    const hr = Math.max(36, Math.min(72, 130*(0.28+lp.corner)));
    const head = rrect(44, 72, 168, 134, hr);
    const ears = ear === "round" ? [circleD(72,74,30), circleD(184,74,30)] : (ear === "crest" ? [polyD([[102,76],[128,30],[154,76]])] : [polyD([[56,104],[66,36],[110,80]]), polyD([[200,104],[190,36],[146,80]])]);
    const er = (mode === "micro" ? 14 : 12.5)*es;
    const holes = [circleD(96,134,er,true)];
    if (expr === "wink" && mode !== "micro") holes.push(rrect(144,129,er*2.1,10,5,true));
    else if (expr === "curious") holes.push(circleD(160,128,er*1.18,true));
    else holes.push(circleD(160,134,er,true));
    if (mode !== "micro") holes.push(rrect(114,166,28,9,4.5,true));
    const out = [`<path fill="${ink}" d="${ears.join(" ")}"/>`, `<path fill="${ink}" fill-rule="evenodd" d="${head} ${holes.join(" ")}"/>`];
    if (mode !== "micro") out.push(`<path fill="${acc}" d="${circleD(128, ear!=="crest"?52:30, 11)}"/>`);
    return out;
  }
  // slit-monogram (full parity with dna_forge.py)
  const g = String(spec.params.glyph || "H").toUpperCase();
  const w = Math.max(24, Math.min(46, CANVAS*lp.stroke*1.45)), gp = Math.max(14, Math.min(30, CANVAS*lp.gap*1.15)), r = Math.max(2, w*lp.corner*0.6);
  const x0=44, y0=36, x1=212, y1=220, bw=168, bh=184, cx=128, cy=128;
  let out = [];
  if (g === "H") {
    const barW = bw - 2*w - 2*gp*0.35;
    out = [`<path fill="${ink}" d="${rrect(x0,y0,w,bh,r)} ${rrect(x1-w,y0,w,bh,r)}"/>`, `<path fill="${acc}" d="${rrect(cx-barW/2,cy-w*0.45,barW,w*0.9,r)}"/>`];
  } else if (g === "O") {
    out = [`<path fill="${ink}" fill-rule="evenodd" d="${rrect(38,38,180,180,90)} ${rrect(38+w,38+w,180-2*w,180-2*w,Math.max(12,90-w),true)}"/>`];
    if (mode !== "micro") out.push(`<path fill="${acc}" d="${circleD(128,128,Math.max(14,(180-2*w)*0.24))}"/>`);
  } else if (g === "T") {
    out = [`<path fill="${ink}" d="${rrect(x0,y0,bw,w,r)}"/>`, `<path fill="${acc}" d="${rrect(cx-w/2,y0+w+gp*0.7,w,bh-w-gp*0.7,r)}"/>`];
  } else if (g === "L") {
    out = [`<path fill="${ink}" d="${rrect(x0,y0,w,bh,r)}"/>`, `<path fill="${acc}" d="${rrect(x0+w+gp*0.7,y1-w,bw-w-gp*0.7,w,r)}"/>`];
  } else if (g === "C") {
    const or = 90, ir = 90 - w;
    const d = `M${f(128+or*0.707)} ${f(128-or*0.707)} A${f(or)} ${f(or)} 0 1 0 ${f(128+or*0.707)} ${f(128+or*0.707)} L${f(128+ir*0.707)} ${f(128+ir*0.707)} A${f(ir)} ${f(ir)} 0 1 1 ${f(128+ir*0.707)} ${f(128-ir*0.707)} Z`;
    out = [`<path fill="${ink}" d="${d}"/>`, `<path fill="${acc}" d="${circleD(182,128,Math.max(15,w*0.52))}"/>`];
  } else if (g === "N") {
    const diag = polyD([[x0+w*0.85,y0],[x0+w*1.85,y0],[x1-w*0.85,y1],[x1-w*1.85,y1]]);
    out = [`<path fill="${ink}" d="${rrect(x0,y0,w,bh,r)} ${rrect(x1-w,y0,w,bh,r)}"/>`, `<path fill="${acc}" d="${diag}"/>`];
  } else if (g === "M") {
    const mw = Math.min(w*0.9, 34);
    const v = polyD([[x0+mw+4,y0],[cx,y0+82],[x1-mw-4,y0],[x1-mw-4,y0+44],[cx,y0+126],[x0+mw+4,y0+44]]);
    out = [`<path fill="${ink}" d="${rrect(x0-4,y0,mw,bh,r)} ${rrect(x1-mw+4,y0,mw,bh,r)}"/>`, `<path fill="${acc}" d="${v}"/>`];
  } else if (g === "A") {
    const peak = polyD([[106,y0],[150,y0],[x1+6,y1],[x1-w+4,y1],[128,y0+68],[x0+w-4,y1],[x0-6,y1]]);
    out = [`<path fill="${ink}" d="${peak}"/>`, `<path fill="${acc}" d="${rrect(96,152,64,w*0.82,r)}"/>`];
  } else if (g === "K") {
    const arm1 = polyD([[x0+w+gp*0.6,cy-8],[x1-36,y0],[x1+6,y0],[x0+w+gp*0.6+44,cy-8]]);
    const arm2 = polyD([[x0+w+gp*0.6,cy+8],[x0+w+gp*0.6+44,cy+8],[x1+6,y1],[x1-36,y1]]);
    out = [`<path fill="${ink}" d="${rrect(x0,y0,w,bh,r)}"/>`, `<path fill="${ink}" d="${arm1}"/>`, `<path fill="${acc}" d="${arm2}"/>`];
  } else if (g === "S") {
    const sh = Math.max(24, Math.min(w*0.95, (bh-2*gp)/3));
    out = [`<path fill="${ink}" d="${rrect(x0,y0,bw,sh,r)} ${rrect(x0,y1-sh,bw,sh,r)}"/>`, `<path fill="${acc}" d="${rrect(x0+18,cy-sh/2,bw-36,sh,r)}"/>`];
  } else if (g === "E") {
    const sh = Math.max(26, Math.min(w*0.95, 38));
    out = [`<path fill="${ink}" d="${rrect(x0,y0,bw,sh,r)} ${rrect(x0,y1-sh,bw,sh,r)}"/>`, `<path fill="${acc}" d="${rrect(x0,cy-sh/2,bw*0.72,sh,r)}"/>`];
  } else if (g === "Z") {
    const sh = Math.max(26, Math.min(w*0.92, 36));
    const diag = polyD([[x1-44,y0+sh+8],[x1,y0+sh+8],[x0+44,y1-sh-8],[x0,y1-sh-8]]);
    out = [`<path fill="${ink}" d="${rrect(x0,y0,bw,sh,r)} ${rrect(x0,y1-sh,bw,sh,r)}"/>`, `<path fill="${acc}" d="${diag}"/>`];
  } else if (g === "P") {
    const bo = rrect(x0+w+gp*0.55, y0, bw-w-gp*0.55, 114, 57);
    const bi = rrect(x0+w+gp*0.55+w*0.72, y0+w*0.72, bw-w-gp*0.55-w*1.44, 114-w*1.44, Math.max(8,57-w*0.72), true);
    out = [`<path fill="${ink}" d="${rrect(x0,y0,w,bh,r)}"/>`, `<path fill="${acc}" fill-rule="evenodd" d="${bo} ${bi}"/>`];
  } else if (g === "V") {
    const left = polyD([[x0,y0],[x0+w+4,y0],[128,y1-36],[128,y1],[x0,y0+24]]);
    const right = polyD([[x1-w-4,y0],[x1,y0],[x1,y0+24],[128,y1],[128,y1-36]]);
    out = [`<path fill="${ink}" d="${left}"/>`, `<path fill="${acc}" d="${right}"/>`];
  } else if (g === "X") {
    const a1 = polyD([[x0,y0],[x0+42,y0],[x1,y1],[x1-42,y1]]);
    const b1 = polyD([[x1-42,y0],[x1,y0],[x0+42,y1],[x0,y1]]);
    out = [`<path fill="${ink}" d="${a1}"/>`, `<path fill="${acc}" d="${b1}"/>`];
  } else {
    const outer = rrect(38, 38, 180, 180, 32);
    const inner = rrect(38+w, 38+w, 180-2*w, 180-2*w, Math.max(8,32-w*0.6), true);
    out = [`<path fill="${ink}" fill-rule="evenodd" d="${outer} ${inner}"/>`, `<path fill="${acc}" d="${rrect(128-w*0.45,92,w*0.9,72,r)}"/>`];
  }
  if (mode === "hero" && g !== "O" && g !== "FRAME") out.push(`<path fill="${ink}" d="${circleD(x1-8,y0+8,5)}"/>`);
  return out;
}
function escXml(str) {
  return String(str).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}
function svgText(spec, mode) {
  const oy = Math.round(CANVAS * lodParams(spec.params, mode).oy * 100) / 100;
  const tr = Math.abs(oy) >= 0.2 ? ` transform="translate(0 ${f(oy)})"` : "";
  const title = escXml((spec.name || "Sigil") + " logo");
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img">\n  <title>${title}</title>\n  <g${tr}>\n    ${buildElems(spec, mode).join("\n    ")}\n  </g>\n</svg>\n`;
}
function hexLum(hx) {
  const m = String(hx || "").trim().match(/^#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})$/);
  if (!m) return 0;
  let h = m[1];
  if (h.length === 3) h = h.split("").map(x => x + x).join("");
  const c = h.match(/.{2}/g).map(x => parseInt(x,16)/255).map(v => v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4));
  return 0.2126*c[0] + 0.7152*c[1] + 0.0722*c[2];
}
function ratio(a, b) { const la=hexLum(a), lb=hexLum(b); return (Math.max(la,lb)+0.05)/(Math.min(la,lb)+0.05); }
function recolorForSurface(svg, s, mode) {
  const inkRe = new RegExp(s.palette.ink.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "gi");
  const accRe = new RegExp(s.palette.accent.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "gi");
  if (mode === "tile") {
    const fg = ratio("#FFFFFF", s.palette.accent) >= ratio("#141619", s.palette.accent) ? "#FFFFFF" : "#141619";
    return svg.replace(inkRe, fg).replace(accRe, fg);
  }
  if (mode === "dark") {
    return svg.replace(inkRe, "#F5F6F8").replace(accRe, s.palette.accent_dark || s.palette.accent);
  }
  return svg;
}

function populateVariant(spec) {
  const sel = document.getElementById("variantSelect"), wrap = document.getElementById("variantWrap"), lbl = document.getElementById("variantLabel");
  const subSel = document.getElementById("subSelect"), subWrap = document.getElementById("subWrap"), subLbl = document.getElementById("subLabel");
  sel.innerHTML = "";
  subSel.innerHTML = "";
  subWrap.style.display = "none";

  let opts = [], key = "";
  if (spec.archetype === "modern-seal") {
    lbl.textContent = "印纹 Motif"; key = "motif"; opts = ["arch-gate","grid-cut","monogram-h","twin-pillars","cross-slit"];
    subWrap.style.display = "block";
    subLbl.textContent = "刻法 Seal Style";
    [["yang","yang（朱文阳刻）"],["yin","yin（白文阴刻）"]].forEach(([v,t]) => {
      const el = document.createElement("option"); el.value = v; el.textContent = t;
      if ((spec.params.seal_style || "yang") === v) el.selected = true;
      subSel.appendChild(el);
    });
    subSel.onchange = () => { spec.params.seal_style = subSel.value; render(); };
  } else if (spec.archetype === "slit-monogram") {
    lbl.textContent = "字母 Glyph"; key = "glyph"; opts = ["H","O","T","L","C","N","M","A","K","S","E","Z","P","V","X","frame"];
  } else if (spec.archetype === "character-badge") {
    lbl.textContent = "耳型 Ear"; key = "ear_style"; opts = ["cat","round","crest"];
    subWrap.style.display = "block";
    subLbl.textContent = "表情 Expression";
    [["calm","calm（平静）"],["wink","wink（眨眼）"],["curious","curious（好奇）"]].forEach(([v,t]) => {
      const el = document.createElement("option"); el.value = v; el.textContent = t;
      if ((spec.params.expression || "calm") === v) el.selected = true;
      subSel.appendChild(el);
    });
    subSel.onchange = () => { spec.params.expression = subSel.value; render(); };
  } else if (spec.archetype === "folded-ribbon") {
    lbl.textContent = "折角 Angle"; key = "fold_angle"; opts = ["15","30","45"];
  } else if (spec.archetype === "keystone-stack") {
    lbl.textContent = "层数 Slabs"; key = "slab_count"; opts = ["2","3"];
  } else {
    wrap.style.visibility = "hidden";
    return;
  }
  wrap.style.visibility = "visible";
  opts.forEach(o => { const el = document.createElement("option"); el.value = o; el.textContent = o; if (String(spec.params[key]) === o) el.selected = true; sel.appendChild(el); });
  sel.onchange = () => { spec.params[key] = (key==="fold_angle"||key==="slab_count") ? +sel.value : sel.value; render(); };
}
function syncControls() {
  const s = SPECS[activeIdx];
  document.getElementById("archetype").value = s.archetype;
  document.getElementById("corner").value = s.params.corner_ratio ?? 0.22;
  document.getElementById("stroke").value = s.params.stroke_ratio ?? 0.09;
  document.getElementById("gap").value = s.params.gap_ratio ?? 0.06;
  document.getElementById("offsetY").value = s.params.optical_offset_y ?? -0.01;
  document.getElementById("cInk").value = s.palette.ink;
  document.getElementById("cAccent").value = s.palette.accent;
  document.getElementById("cPaper").value = s.palette.paper;
  document.getElementById("cDark").value = s.palette.dark_surface;
  populateVariant(s);
}
function setSurfActive(mode) {
  surf = mode;
  document.querySelectorAll("#surfSeg button").forEach(c => c.classList.toggle("active", c.dataset.surf === mode));
}
function render() {
  const s = SPECS[activeIdx];
  document.getElementById("vCorner").textContent = (+s.params.corner_ratio).toFixed(2);
  document.getElementById("vStroke").textContent = (+s.params.stroke_ratio).toFixed(3);
  document.getElementById("vGap").textContent = (+s.params.gap_ratio).toFixed(3);
  document.getElementById("vOff").textContent = (+s.params.optical_offset_y).toFixed(3);
  const svg = svgText(s, lod);
  const st = document.getElementById("stage");
  st.className = "stage" + (surf === "grey" ? " grey" : "");
  st.style.background = surf === "dark" ? s.palette.dark_surface : (surf === "tile" ? s.palette.accent : s.palette.paper);
  const mountSvg = recolorForSurface(svg, s, surf);
  document.getElementById("heroMount").innerHTML = mountSvg;
  const badge = document.getElementById("stageBadge");
  badge.textContent = `${s.archetype} · ${lod} · ${s.inheritance || "origin"}`;
  const onDarkOrTile = surf === "dark" || (surf === "tile" && ratio("#FFFFFF", s.palette.accent) >= ratio("#141619", s.palette.accent));
  badge.style.color = onDarkOrTile ? "#fff" : "#222";
  badge.style.background = onDarkOrTile ? "rgba(255,255,255,.16)" : "rgba(20,22,25,.08)";

  const microSvg = svgText(s, "micro");
  const stdSvg = svgText(s, "standard");
  const strip = document.getElementById("strip");
  strip.innerHTML = [
    {lbl:"16px", sz:16, cls:"", code:microSvg, bg:s.palette.paper},
    {lbl:"32px", sz:32, cls:"", code:stdSvg, bg:s.palette.paper},
    {lbl:"64px", sz:64, cls:"", code:stdSvg, bg:s.palette.paper},
    {lbl:"圆头像", sz:52, box:72, cls:"circle", code:stdSvg, bg:s.palette.paper},
    {lbl:"微信方标", sz:52, box:72, cls:"squircle", code:recolorForSurface(stdSvg, s, "tile"), bg:s.palette.accent},
  ].map(it => {
    const b = it.box || (it.sz + 16);
    const sized = it.code.replace('width="256" height="256"', `width="${it.sz}" height="${it.sz}"`);
    return `<div class="mini"><div class="box ${it.cls}" style="width:${b}px;height:${b}px;background:${it.bg}">${sized}</div><span>${it.lbl}</span></div>`;
  }).join("");

  const rInk = ratio(s.palette.ink, s.palette.paper), rAcc = ratio(s.palette.accent, s.palette.paper), rDk = ratio(s.palette.accent_dark || s.palette.accent, s.palette.dark_surface);
  document.getElementById("wcagBox").innerHTML =
    `<span class="${rInk>=3?'pass':'warn'}">Ink/Paper ${rInk.toFixed(1)}:1</span>` +
    `<span class="${rAcc>=3?'pass':'warn'}">Accent/Paper ${rAcc.toFixed(1)}:1</span>` +
    `<span class="${rDk>=3?'pass':'warn'}">Dark ${rDk.toFixed(1)}:1</span>`;
  const clean = Object.assign({}, s); delete clean._custom_inner;
  document.getElementById("dnaOut").textContent = JSON.stringify(clean, null, 2);
}

const tabsEl = document.getElementById("tabs");
SPECS.forEach((sp, i) => {
  const b = document.createElement("button");
  b.className = "tab" + (i === 0 ? " active" : "");
  b.textContent = sp.name || sp.slug;
  b.onclick = () => { activeIdx = i; [...tabsEl.children].forEach((c,j)=>c.classList.toggle("active",j===i)); syncControls(); render(); };
  tabsEl.appendChild(b);
});
document.querySelectorAll("#lodSeg button").forEach(b => b.onclick = () => { lod = b.dataset.lod; [...b.parentNode.children].forEach(c=>c.classList.toggle("active",c===b)); render(); });
document.querySelectorAll("#surfSeg button").forEach(b => b.onclick = () => { setSurfActive(b.dataset.surf); render(); });
document.getElementById("archetype").onchange = (e) => { SPECS[activeIdx].archetype = e.target.value; populateVariant(SPECS[activeIdx]); render(); };
[["corner","corner_ratio"],["stroke","stroke_ratio"],["gap","gap_ratio"],["offsetY","optical_offset_y"]].forEach(([id,k]) => {
  document.getElementById(id).oninput = (e) => { SPECS[activeIdx].params[k] = +e.target.value; render(); };
});
[["cInk","ink"],["cAccent","accent"],["cPaper","paper"],["cDark","dark_surface"]].forEach(([id,k]) => {
  document.getElementById(id).oninput = (e) => {
    SPECS[activeIdx].palette[k] = e.target.value.toUpperCase();
    if (surf === "grey") setSurfActive("light");
    render();
  };
});
document.getElementById("btnDownload").onclick = () => {
  const s = SPECS[activeIdx];
  const blob = new Blob([svgText(s, lod)], { type: "image/svg+xml;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `${s.slug}-${lod}.svg`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  document.getElementById("toast").textContent = `已下载 ${s.slug}-${lod}.svg`;
};
document.getElementById("btnCopy").onclick = async () => {
  const clean = Object.assign({}, SPECS[activeIdx]); delete clean._custom_inner;
  const txt = JSON.stringify(clean, null, 2);
  const toast = document.getElementById("toast");
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(txt);
      toast.textContent = "已复制更新后的 brand-dna.json";
      return;
    }
  } catch {}
  try {
    const ta = document.createElement("textarea");
    ta.value = txt;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand && document.execCommand("copy");
    document.body.removeChild(ta);
    toast.textContent = ok ? "已复制更新后的 brand-dna.json" : "请从下方代码块手动全选复制 JSON";
  } catch {
    toast.textContent = "请从下方代码块手动全选复制 JSON";
  }
};
syncControls();
render();
</script>
</body>
</html>
"""


def _load_spec(path: str) -> Dict[str, Any]:
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    dna = sc.validate_dna(raw)
    if dna.get("archetype") == "custom-svg":
        cpath = dna.get("params", {}).get("custom_svg_path", "")
        if cpath and os.path.exists(cpath):
            with open(cpath, encoding="utf-8", errors="ignore") as sf:
                txt = sf.read()
            import re
            m = re.search(r"<svg\b[^>]*>(.*)</svg>", txt, re.S)
            dna["_custom_inner"] = (m.group(1) if m else txt).strip()
    return dna


def build_lab(spec_paths: List[str], out_path: str) -> str:
    specs = [_load_spec(p) for p in spec_paths]
    title = html.escape(specs[0].get("name", "Sigil"))
    page = (
        HTML_TEMPLATE
        .replace("__PAGE_TITLE__", title)
        .replace("__SPECS_JSON__", json.dumps(specs, ensure_ascii=False).replace("</", "<\\/"))
    )
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(page)
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate zero-CDN offline parametric Logo Lab HTML")
    ap.add_argument("spec", help="Primary DNA or spec JSON")
    ap.add_argument("--extra-specs", nargs="*", default=[], help="Additional candidate spec/DNA JSON files")
    ap.add_argument("-o", "--out", default="logo-lab.html", help="Output HTML path")
    args = ap.parse_args()
    out = build_lab([args.spec] + list(args.extra_specs), args.out)
    print(f"wrote offline Logo Lab -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
