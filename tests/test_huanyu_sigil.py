from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.path.join(REPO_ROOT, "skills", "huanyu-sigil")
SCRIPTS_DIR = os.path.join(SKILL_DIR, "scripts")

sys.dont_write_bytecode = True
sys.path.insert(0, SCRIPTS_DIR)

import battlefield_sim  # noqa: E402
import compile_touchpoints  # noqa: E402
import dna_forge  # noqa: E402
import prompt_forge  # noqa: E402
import sigil_audit  # noqa: E402
import sigil_core  # noqa: E402
import sigil_lab  # noqa: E402


class TestRepoHygiene(unittest.TestCase):
    def test_claude_md_points_to_agents(self) -> None:
        with open(os.path.join(REPO_ROOT, "CLAUDE.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read().strip(), "@AGENTS.md")

    def test_skill_frontmatter_and_line_caps(self) -> None:
        skill_md = os.path.join(SKILL_DIR, "SKILL.md")
        with open(skill_md, encoding="utf-8") as fh:
            content = fh.read()
        self.assertTrue(content.startswith("---\n"))
        self.assertIn("name: huanyu-sigil", content)
        self.assertIn("description:", content)
        self.assertIn('version: "0.2.0"', content)
        self.assertLessEqual(len(content.splitlines()), 250)

        refs_dir = os.path.join(SKILL_DIR, "references")
        ref_files = [f for f in os.listdir(refs_dir) if f.endswith(".md")]
        self.assertGreaterEqual(len(ref_files), 6)
        self.assertIn("logo-design-spec.md", ref_files)
        self.assertIn("image-gen-routing.md", ref_files)
        for rf in ref_files:
            p = os.path.join(refs_dir, rf)
            with open(p, encoding="utf-8") as fh:
                self.assertLessEqual(len(fh.read().splitlines()), 250, f"{rf} exceeded 250 lines")

    def test_relative_markdown_links_resolve(self) -> None:
        md_files = [
            os.path.join(REPO_ROOT, "README.md"),
            os.path.join(REPO_ROOT, "AGENTS.md"),
            os.path.join(SKILL_DIR, "SKILL.md"),
        ]
        refs_dir = os.path.join(SKILL_DIR, "references")
        for f in os.listdir(refs_dir):
            if f.endswith(".md"):
                md_files.append(os.path.join(refs_dir, f))

        link_re = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)")
        for md in md_files:
            with open(md, encoding="utf-8") as fh:
                text = fh.read()
            base = os.path.dirname(md)
            for target in link_re.findall(text):
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                resolved = os.path.normpath(os.path.join(base, target))
                # Examples are allowed to be checked by existence
                self.assertTrue(os.path.exists(resolved), f"Broken link in {md}: {target} -> {resolved}")


class TestDnaForgeAndArchetypes(unittest.TestCase):
    def test_all_archetypes_produce_clean_audited_svgs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            # Prepare custom svg fixture
            custom_path = os.path.join(tmp, "custom.svg")
            with open(custom_path, "w", encoding="utf-8") as fh:
                fh.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><path fill="currentColor" d="M48 48 H208 V208 H48 Z"/></svg>')

            for arch in dna_forge.ARCHETYPES:
                spec = {
                    "slug": f"test-{arch}",
                    "name": f"测试-{arch}",
                    "name_en": arch.upper(),
                    "handle": f"test-{arch}",
                    "archetype": arch,
                    "params": {"custom_svg_path": custom_path} if arch == "custom-svg" else {},
                }
                out_dir = os.path.join(tmp, arch)
                paths = dna_forge.forge_all(spec, out_dir)
                for key in ("hero", "standard", "micro", "responsive_lod", "living", "dna", "logo_design_md"):
                    self.assertTrue(os.path.exists(paths[key]), f"Missing {key} for {arch}")

                for svg_key in ("hero", "standard", "micro"):
                    raw, root = sigil_core.load_svg(paths[svg_key])
                    self.assertEqual(root.get("viewBox"), "0 0 256 256")
                    self.assertNotIn("<text", raw)
                    self.assertIn("<title", raw)
                    rep = sigil_audit.audit(paths[svg_key], bg="#F7F6F2", dark_bg="#111317")
                    fails = [f for f in rep["findings"] if f["level"] == "FAIL"]
                    slop_warns = [f for f in rep["findings"] if f["level"] == "WARN" and f["code"].startswith(("slop-", "white-knockout", "near-miss-angle"))]
                    self.assertEqual(fails, [], f"{arch}/{svg_key} FAILs: {fails}")
                    self.assertEqual(slop_warns, [], f"{arch}/{svg_key} WARN/slop: {slop_warns}")
                    self.assertGreaterEqual(rep["score"], 90, f"{arch}/{svg_key} score too low: {rep}")

                with open(paths["responsive_lod"], encoding="utf-8") as fh:
                    resp_raw = fh.read()
                for cls in ("lod-micro", "lod-standard", "lod-hero"):
                    self.assertIn(cls, resp_raw)

                with open(paths["living"], encoding="utf-8") as fh:
                    living_raw = fh.read()
                self.assertIn("prefers-reduced-motion: no-preference", living_raw)

    def test_character_badge_ears_separate_from_evenodd_head(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for ear in ("round", "cat", "crest"):
                spec = {
                    "slug": f"char-{ear}",
                    "name": f"角色-{ear}",
                    "archetype": "character-badge",
                    "params": {"ear_style": ear, "expression": "curious"},
                }
                paths = dna_forge.forge_all(spec, os.path.join(tmp, ear))
                raw, root = sigil_core.load_svg(paths["standard"])
                path_els = [el for el in root.iter() if sigil_core.local_tag(el.tag) == "path"]
                self.assertGreaterEqual(len(path_els), 3, f"Expected separate ears, head+holes, and accent for {ear}")
                evenodd_paths = [el for el in path_els if el.get("fill-rule") == "evenodd"]
                self.assertEqual(len(evenodd_paths), 1, f"Expected 1 evenodd path for {ear}")
                # Separate non-evenodd ear path must precede head+holes evenodd path
                self.assertIsNone(path_els[0].get("fill-rule"))
                self.assertEqual(path_els[1].get("fill-rule"), "evenodd")
                self.assertNotIn("NaN", raw)
                rep = sigil_audit.audit(paths["standard"], bg="#F7F6F2", dark_bg="#111317")
                self.assertGreaterEqual(rep["score"], 90, f"{ear} audit too low: {rep}")

    def test_lineage_inheritance_modes(self) -> None:
        parent = sigil_core.validate_dna({
            "slug": "parent-ip",
            "name": "母体",
            "handle": "huanyu-hibiki",
            "archetype": "modern-seal",
            "palette": {
                "ink": "#141619",
                "accent": "#C84B31",
                "accent_dark": "#E26A50",
                "paper": "#F7F6F2",
                "dark_surface": "#111317",
            },
            "params": {"corner_ratio": 0.18},
            "motion": "stamp-settle",
            "container_style": "squircle",
        })
        child_spec = {
            "slug": "child-app",
            "name": "子产品",
            "archetype": "portal-frame",
            "palette": {"accent": "#2B5B84", "accent_dark": "#5B9BD5", "paper": "#FFFFFF"},
            "params": {"corner_ratio": 0.35},
            "motion": "slit-breathe",
        }
        fam = sigil_core.merge_lineage(child_spec, parent, mode="family")
        self.assertEqual(fam["palette"]["accent"], "#C84B31")
        self.assertEqual(fam["params"]["corner_ratio"], 0.18)
        self.assertEqual(fam["motion"], "stamp-settle")
        self.assertEqual(fam["endorsed_by"], "huanyu-hibiki")

        end = sigil_core.merge_lineage(child_spec, parent, mode="endorsed")
        self.assertEqual(end["palette"]["accent"], "#2B5B84")
        self.assertEqual(end["palette"]["ink"], "#141619")
        self.assertEqual(end["palette"]["paper"], "#F7F6F2")
        self.assertEqual(end["params"]["corner_ratio"], 0.18)
        self.assertEqual(end["endorsed_by"], "huanyu-hibiki")

        ind = sigil_core.merge_lineage(child_spec, parent, mode="standalone")
        self.assertEqual(ind["palette"]["accent"], "#2B5B84")
        self.assertEqual(ind["palette"]["paper"], "#FFFFFF")
        self.assertEqual(ind["params"]["corner_ratio"], 0.35)
        self.assertIsNone(ind["endorsed_by"])


class TestAuditCircuitBreaker(unittest.TestCase):
    def _audit_xml(self, svg_text: str, bg: str = "#FFFFFF") -> dict:
        with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as tf:
            tf.write(svg_text)
            path = tf.name
        try:
            return sigil_audit.audit(path, bg=bg)
        finally:
            os.unlink(path)

    def test_catches_live_text_and_raster(self) -> None:
        r = self._audit_xml(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">'
            '<text x="10" y="50">Bad</text><image href="x.png" width="10" height="10"/></svg>'
        )
        codes = {f["code"] for f in r["findings"]}
        self.assertIn("live-text", codes)
        self.assertIn("raster-image", codes)

    def test_catches_slop_and_craft_flaws(self) -> None:
        dots = "".join(f'<circle cx="{20 + i * 16}" cy="100" r="6" fill="#000000"/>' for i in range(12))
        opac = '<rect x="10" y="10" width="40" height="40" opacity="0.2"/><rect x="60" y="10" width="40" height="40" opacity="0.3"/><rect x="110" y="10" width="40" height="40" opacity="0.4"/>'
        bad = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">'
            f'{dots}{opac}'
            '<rect x="20" y="140" width="90" height="90" fill="#141619"/>'
            '<rect x="45" y="165" width="30" height="30" fill="#ffffff"/>'
            '<line x1="20" y1="20" x2="180" y2="23" stroke="#eeeeee" stroke-width="2"/>'
            '</svg>'
        )
        r = self._audit_xml(bad, bg="#FFFFFF")
        codes = {f["code"] for f in r["findings"]}
        for expected in ("slop-dot-swarm", "slop-opacity-mud", "slop-hairline", "white-knockout", "near-miss-angle", "low-contrast"):
            self.assertIn(expected, codes, f"Missing expected finding {expected} in {codes}")


class TestOfflineHtmlAndTouchpointCompiler(unittest.TestCase):
    def test_zero_cdn_lab_and_battlefield(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            paths = dna_forge.forge_all({"slug": "环宇", "name": "环宇", "name_en": "HUANYU", "handle": "huanyu-hibiki", "archetype": "modern-seal"}, tmp)
            lab_html = os.path.join(tmp, "lab.html")
            bf_html = os.path.join(tmp, "bf.html")
            sigil_lab.build_lab([paths["dna"]], lab_html)
            battlefield_sim.build_battlefield([paths["standard"]], ["环宇"], ["现代朱文印"], sigil_core.load_dna(paths["dna"]), 1, True, bf_html)

            for hp in (lab_html, bf_html):
                with open(hp, encoding="utf-8") as fh:
                    txt = fh.read()
                self.assertNotRegex(txt, r'<script[^>]+src="https?://')
                self.assertNotRegex(txt, r'<link[^>]+href="https?://')
                self.assertNotIn("fonts.googleapis.com", txt)
                self.assertIn("<script>", txt)

            with open(bf_html, encoding="utf-8") as fh:
                bf_txt = fh.read()
            for marker in ("微信", "X / GitHub", "15 个拥挤浏览器 Tab", "macOS Dock", "水印", "CLI"):
                self.assertIn(marker, bf_txt)

            if shutil.which("node"):
                for hp in (lab_html, bf_html):
                    with open(hp, encoding="utf-8") as fh:
                        html_txt = fh.read()
                    scripts = re.findall(r"<script>(.*?)</script>", html_txt, re.S)
                    self.assertGreaterEqual(len(scripts), 1, f"No inline <script> in {hp}")
                    for idx, js_code in enumerate(scripts):
                        js_path = os.path.join(tmp, f"{os.path.basename(hp)}-{idx}.js")
                        with open(js_path, "w", encoding="utf-8") as jf:
                            jf.write(js_code)
                        chk = subprocess.run(["node", "--check", js_path], capture_output=True, text=True)
                        self.assertEqual(chk.returncode, 0, f"JS syntax error in {hp} script[{idx}]:\n{chk.stderr}")

                with open(lab_html, encoding="utf-8") as fh:
                    lab_txt = fh.read()
                lab_js = re.findall(r"<script>(.*?)</script>", lab_txt, re.S)[0]
                harness_path = os.path.join(tmp, "lab_harness.js")
                lab_js_path = os.path.join(tmp, "lab_inline.js")
                with open(lab_js_path, "w", encoding="utf-8") as jf:
                    jf.write(lab_js)
                harness = f"""
const fs = require('fs');
const vm = require('vm');
const els = new Map();
function makeEl(tag, dataset = {{}}) {{
  const classes = new Set();
  const children = [];
  const el = {{
    tagName: tag.toUpperCase(),
    value: '',
    textContent: '',
    innerHTML: '',
    style: {{}},
    dataset,
    children,
    parentNode: null,
    classList: {{
      add(c) {{ classes.add(c); }},
      remove(c) {{ classes.delete(c); }},
      toggle(c, force) {{
        if (force === undefined) {{ if (classes.has(c)) classes.delete(c); else classes.add(c); }}
        else if (force) classes.add(c); else classes.delete(c);
      }},
      contains(c) {{ return classes.has(c); }},
    }},
    appendChild(child) {{ child.parentNode = el; children.push(child); return child; }},
    removeChild(child) {{ const i = children.indexOf(child); if (i >= 0) children.splice(i, 1); }},
    select() {{}},
    click() {{}},
    onchange: null,
    oninput: null,
    onclick: null,
  }};
  return el;
}}
function getEl(id) {{
  if (!els.has(id)) els.set(id, makeEl('div'));
  return els.get(id);
}}
const lodBtns = ['hero','standard','micro'].map(v => makeEl('button', {{ lod: v }}));
const surfBtns = ['grey','light','dark','tile'].map(v => makeEl('button', {{ surf: v }}));
const lodParent = makeEl('div'); lodBtns.forEach(b => lodParent.appendChild(b));
const surfParent = makeEl('div'); surfBtns.forEach(b => surfParent.appendChild(b));
const sandbox = {{
  document: {{
    body: makeEl('body'),
    getElementById: getEl,
    createElement: (t) => makeEl(t),
    querySelectorAll: (sel) => sel === '#lodSeg button' ? lodBtns : (sel === '#surfSeg button' ? surfBtns : []),
    execCommand: () => true,
  }},
  navigator: {{}},
  URL: {{ createObjectURL: () => 'blob:mock', revokeObjectURL: () => {{}} }},
  Blob: class Blob {{ constructor(parts) {{ this.parts = parts; }} }},
  setTimeout: () => {{}},
  console,
}};
vm.runInNewContext(fs.readFileSync({json.dumps(lab_js_path)}, 'utf8'), sandbox);

const assert = (cond, msg) => {{ if (!cond) throw new Error(msg); }};
const initialSvg = getEl('heroMount').innerHTML;
assert(initialSvg.includes('<svg') && initialSvg.includes('<path'), 'initial heroMount missing svg/path');
assert(getEl('tabs').children.length >= 1, 'tabs not populated');
assert(getEl('wcagBox').innerHTML.includes(':1'), 'wcagBox missing contrast ratios');
const parsedDna = JSON.parse(getEl('dnaOut').textContent);
assert(parsedDna.archetype === 'modern-seal', 'dnaOut archetype mismatch');

// Slider change updates SVG
getEl('corner').oninput({{ target: {{ value: '0.05' }} }});
const afterCorner = getEl('heroMount').innerHTML;
assert(afterCorner !== initialSvg, 'corner slider did not update SVG');

// Test tile recolor uses high-contrast fg for both ink and accent
surfBtns[3].onclick();
const tileSvg = getEl('heroMount').innerHTML;
assert(!tileSvg.includes('#C84B31') && !tileSvg.includes('#c84b31'), 'tile mode left accent color identical to bg');
surfBtns[1].onclick();

// Switch through all 7 archetypes
const archs = ['modern-seal','slit-monogram','folded-ribbon','portal-frame','interlock-link','keystone-stack','character-badge'];
for (const a of archs) {{
  getEl('archetype').onchange({{ target: {{ value: a }} }});
  const out = getEl('heroMount').innerHTML;
  assert(out.includes('<svg') && out.includes('<path'), `archetype ${{a}} failed render`);
}}

// Check slit-monogram glyphs A, K, M, C produce distinct SVGs
getEl('archetype').onchange({{ target: {{ value: 'slit-monogram' }} }});
const glyphSvgs = new Set();
for (const g of ['A','K','M','C']) {{
  getEl('variantSelect').value = g;
  getEl('variantSelect').onchange();
  const out = getEl('heroMount').innerHTML;
  assert(out.includes('<path'), `glyph ${{g}} missing path`);
  glyphSvgs.add(out);
}}
assert(glyphSvgs.size === 4, 'slit-monogram glyphs A/K/M/C did not produce 4 distinct SVGs');

// Verify character-badge round ears render separate from evenodd head+holes
getEl('archetype').onchange({{ target: {{ value: 'character-badge' }} }});
getEl('variantSelect').value = 'round';
getEl('variantSelect').onchange();
const charSvg = getEl('heroMount').innerHTML;
const pathMatches = charSvg.match(/<path\\b[^>]*>/g) || [];
assert(pathMatches.length >= 2, 'character-badge round ears should emit >=2 path elements');
assert(!pathMatches[0].includes('evenodd'), 'character-badge ears path must not use evenodd with head');
assert(pathMatches[1].includes('evenodd'), 'character-badge head+holes path should use evenodd');
console.log('LAB_SMOKE_OK');
"""
                with open(harness_path, "w", encoding="utf-8") as hf:
                    hf.write(harness)
                run_res = subprocess.run(["node", harness_path], capture_output=True, text=True)
                self.assertEqual(run_res.returncode, 0, f"Logo Lab runtime smoke failed:\n{run_res.stdout}\n{run_res.stderr}")
                self.assertIn("LAB_SMOKE_OK", run_res.stdout)

    def test_compile_touchpoints_ip_and_product(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            paths = dna_forge.forge_all(
                {"slug": "脉笺", "name": "脉笺", "name_en": "PulsePad", "handle": "pulsepad", "archetype": "portal-frame"},
                tmp,
            )
            dist = os.path.join(tmp, "dist")
            res = compile_touchpoints.compile_all(
                paths["standard"], paths["dna"], dist, mode="both",
                micro_svg=paths["micro"], living_svg=paths["living"], responsive_svg=paths["responsive_lod"],
            )
            expected = [
                "svg/pulsepad-master.svg",
                "svg/pulsepad-black.svg",
                "svg/pulsepad-white.svg",
                "svg/pulsepad-micro.svg",
                "svg/pulsepad-responsive-lod.svg",
                "svg/pulsepad-living.svg",
                "icons/favicon.svg",
                "icons/avatar-circle.svg",
                "icons/avatar-rounded.svg",
                "icons/app-icon-light.svg",
                "icons/app-icon-dark.svg",
                "icons/site.webmanifest",
                "icons/head-snippet.html",
                "ip/watermark-light.svg",
                "ip/watermark-dark.svg",
                "ip/social-banner-1500x500.svg",
                "ip/identity-card.html",
                "product/brand-tokens.css",
                "product/BrandLogo.tsx",
                "product/readme-header-snippet.md",
                "product/og-card-1200x630.svg",
                "product/cli-banner.txt",
                "brand-dna.json",
                "LOGO-DESIGN.md",
                "prompts/image-gen-prompts.md",
                "USAGE-GUIDE.md",
            ]
            for rel in expected:
                self.assertTrue(os.path.exists(os.path.join(dist, rel)), f"Missing {rel}")

            with open(os.path.join(dist, "icons/favicon.svg"), encoding="utf-8") as fh:
                fav = fh.read()
            self.assertIn("prefers-color-scheme: dark", fav)
            ET.fromstring(fav)

            with open(os.path.join(dist, "icons/app-icon-dark.svg"), encoding="utf-8") as fh:
                app_dark = fh.read()
            ET.fromstring(app_dark)
            with open(os.path.join(dist, "brand-dna.json"), encoding="utf-8") as fh:
                _dna_chk = json.load(fh)
            self.assertIn("#F5F6F8".lower(), app_dark.lower(), "app-icon-dark should lift ink to #F5F6F8")
            self.assertIn(
                _dna_chk["palette"]["accent_dark"].lower(),
                app_dark.lower(),
                "app-icon-dark must preserve accent_dark instead of flattening to white monochrome",
            )

            with open(os.path.join(dist, "product/brand-tokens.css"), encoding="utf-8") as fh:
                css = fh.read()
            self.assertIn("prefers-color-scheme: dark", css)
            self.assertIn("--sigil-accent:", css)

            with open(os.path.join(dist, "product/BrandLogo.tsx"), encoding="utf-8") as fh:
                tsx = fh.read()
            self.assertIn("prefers-reduced-motion", tsx)

            with open(os.path.join(dist, "brand-dna.json"), encoding="utf-8") as fh:
                dna = json.load(fh)
            self.assertEqual(dna["slug"], "pulsepad")
            self.assertGreaterEqual(res["audit_score"], 90)

    def test_prompt_forge_spec_and_dual_channel_prompts(self) -> None:
        dna = sigil_core.validate_dna({
            "slug": "pulsepad",
            "name": "脉笺",
            "name_en": "PulsePad",
            "handle": "pulsepad",
            "tagline": "把零散灵感折叠成清晰结构",
            "entity_type": "personal-product",
            "archetype": "character-badge",
            "palette": {"ink": "#141619", "accent": "#2B5B84", "accent_dark": "#6AA8DF", "paper": "#F7F6F2", "dark_surface": "#111317"},
        })
        spec_md = prompt_forge.render_logo_design_md(dna, audit_info={"score": 99, "anchors": 24, "colors": ["#141619", "#2B5B84"]})
        for section in (
            "## 1. Identity & Lineage",
            "## 2. Form & Line Grammar",
            "## 3. Color System",
            "## 4. Typography & CJK Lockup",
            "## 5. Optical Scale & LOD",
            "## 6. Container & Safe Zones",
            "## 7. Living Motion & Terminal Identity",
            "## 8. Rendering & Image-Gen Contract",
            "## 9. Hard Don'ts & Quality Gate",
        ):
            self.assertIn(section, spec_md)
        self.assertIn("#2B5B84", spec_md)
        self.assertIn("hybrid-ref", spec_md)
        self.assertIn("99/100", spec_md)

        prompts_md = prompt_forge.render_image_gen_prompts(dna, ref_image_paths=["icons/pulsepad-master-512.png", "svg/pulsepad-black.svg"])
        for token in ("Gemini", "ChatGPT", "Grok", "Recraft V3", "icons/pulsepad-master-512.png", "svg/pulsepad-black.svg", "中文 Prompt", "English Prompt", "Showcase"):
            self.assertIn(token, prompts_md)

        with tempfile.TemporaryDirectory() as tmp:
            dna_p = os.path.join(tmp, "brand-dna.json")
            with open(dna_p, "w", encoding="utf-8") as fh:
                json.dump(dna, fh, ensure_ascii=False)
            proc = subprocess.run(
                [sys.executable, os.path.join(SCRIPTS_DIR, "prompt_forge.py"), "--dna", dna_p, "--out-dir", os.path.join(tmp, "out")],
                capture_output=True, text=True, check=True,
            )
            self.assertIn("LOGO-DESIGN.md", proc.stdout)
            self.assertIn("image-gen-prompts.md", proc.stdout)
            self.assertTrue(os.path.exists(os.path.join(tmp, "out", "LOGO-DESIGN.md")))
            self.assertTrue(os.path.exists(os.path.join(tmp, "out", "image-gen-prompts.md")))

    def test_cli_list_archetypes(self) -> None:
        proc = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS_DIR, "dna_forge.py"), "--list-archetypes"],
            capture_output=True, text=True, check=True,
        )
        self.assertIn("modern-seal", proc.stdout)
        self.assertIn("portal-frame", proc.stdout)


if __name__ == "__main__":
    unittest.main()
