# -*- coding: utf-8 -*-
"""Génère les interfaces de rapport HTML (complets + graphiques) depuis payload.json.

Usage :
  py -3.13 build_rapport.py
  start rapport.html
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

RAPPORT_TMPL = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HEAT · Rapport CP multi-tenseurs</title>
<script src="plotly.min.js"></script>
<style>
:root {
  --bg:#e8eef2; --card:#fff; --ink:#14212b; --muted:#5a6570; --line:#d0dae3;
  --accent:#0f6e6a; --accent2:#1f4e79; --soft:#f4f8f9; --warn:#9a3412;
}
* { box-sizing:border-box; }
html { scroll-behavior:smooth; }
body { margin:0; background:var(--bg); color:var(--ink);
  font:15px/1.5 "Segoe UI","IBM Plex Sans",system-ui,sans-serif; }
a { color:var(--accent2); text-decoration:none; }
a:hover { text-decoration:underline; }
.topbar {
  position:sticky; top:0; z-index:50;
  background:linear-gradient(135deg,#14323f,#0f6e6a 55%,#1f4e79);
  color:#f4faf9; padding:8px 14px 6px; box-shadow:0 2px 12px rgba(0,0,0,.18);
}
.topbar-row { display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-bottom:4px; }
.topbar h1 { margin:0; font:600 15px/1.2 Georgia,serif; flex:1 1 140px; }
.topbar .ext { color:#e8f6f5; font-size:11px; padding:4px 9px; border-radius:999px;
  border:1px solid rgba(255,255,255,.25); background:rgba(255,255,255,.08); text-decoration:none; }
.topbar .ext:hover { background:rgba(255,255,255,.18); }
.grain-toggle {
  display:inline-flex; gap:0; border:1px solid rgba(255,255,255,.28); border-radius:999px; overflow:hidden;
}
.grain-toggle button {
  appearance:none; border:0; cursor:pointer; background:transparent; color:#d7ebe9;
  font:650 11px/1 "Segoe UI",system-ui,sans-serif; padding:5px 10px;
}
.grain-toggle button.on { background:#fff; color:#14323f; }
.topbar.hour-active .grain-toggle button[data-grain="hour"].on {
  background:#fde68a; color:#14323f;
}
.nav-compact {
  display:flex; flex-wrap:wrap; gap:6px; align-items:center;
  border-top:1px solid rgba(255,255,255,.12); padding:6px 0 2px;
}
.fam-row, .tabbar {
  display:flex; flex-wrap:nowrap; gap:3px; align-items:center;
  overflow-x:auto; scrollbar-width:thin; -webkit-overflow-scrolling:touch;
  max-width:100%;
}
.fam-row { flex:0 1 auto; padding:0; border:0; }
.tabbar { flex:1 1 180px; padding:0; min-height:0; }
.fam {
  appearance:none; border:1px solid rgba(255,255,255,.22); cursor:pointer; white-space:nowrap;
  background:rgba(255,255,255,.06); color:#e8f6f5; font:650 11px/1 "Segoe UI",system-ui,sans-serif;
  padding:5px 9px; border-radius:999px; flex:0 0 auto;
}
.fam:hover { background:rgba(255,255,255,.14); }
.fam.on { background:#fff; color:#14323f; border-color:#fff; }
.tab {
  appearance:none; border:0; cursor:pointer; color:#d7ebe9; white-space:nowrap; flex:0 0 auto;
  background:transparent; font:650 11px/1 "Segoe UI",system-ui,sans-serif;
  padding:5px 8px; border-radius:6px; text-align:left;
}
.tab .k { display:inline; font:700 11px/1 "Segoe UI",system-ui,sans-serif; }
.tab .s { display:none; }
.tab:hover { background:rgba(255,255,255,.1); color:#fff; }
.tab.on { background:#fff; color:#14323f; }
.tab.meta .k { font-size:11px; }
.topbar.hour-active #famRow .fam.on,
.topbar.hour-active #tabbar .tab.on {
  box-shadow:0 0 0 1px rgba(253,230,138,.55);
}
.grain-label, #famRowHour, #tabbarHour { display:none !important; }
.subtab .pct {
  margin-left:4px; font-weight:600; opacity:.85; font-variant-numeric:tabular-nums;
}
.comp-signal {
  font:650 12px/1 "Segoe UI",system-ui,sans-serif; color:var(--accent);
  background:#e8f6f5; border:1px solid #c5e4e1; border-radius:999px; padding:4px 10px;
}
.help-btn {
  appearance:none; border:1px solid rgba(255,255,255,.35); cursor:pointer;
  background:rgba(255,255,255,.12); color:#fff; font:700 13px/1 Georgia,serif;
  width:28px; height:28px; border-radius:50%; padding:0;
}
.help-btn:hover, .help-btn.on { background:#fff; color:#14323f; }
.help-box {
  border:1px solid var(--line); border-radius:12px; background:#fff;
  padding:14px 16px; margin:0 0 14px; line-height:1.55;
}
.help-box h3 { margin:0 0 8px; font:600 17px/1.25 Georgia,serif; }
.help-box h4 { margin:16px 0 6px; font-size:14px; }
.help-box p, .help-box li { color:var(--ink); font-size:13.5px; }
.help-box code { background:var(--soft); padding:1px 5px; border-radius:4px; font-size:12px; }
.help-box a { font-weight:650; }
.help-box .cite { color:var(--muted); font-size:12px; margin-top:10px; }
.help-steps { margin:8px 0 0; padding-left:1.2em; }
.help-steps li { margin:4px 0; }
table.actor-metrics tr.actor-excl { opacity:.55; background:#f3f5f7; }
table.actor-metrics tr.actor-excl td { color:#6b7280; }
table.actor-metrics .excl-tag {
  display:inline-block; margin-left:6px; font-size:10px; font-weight:650;
  color:#6b7280; background:#e5e7eb; border-radius:999px; padding:1px 7px;
}
.pubs-panel { margin-top:12px; }
.pubs-toolbar {
  display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin:0 0 10px;
}
.pubs-toolbar .seg {
  display:inline-flex; border:1px solid var(--line); border-radius:999px; overflow:hidden;
}
.pubs-toolbar .seg button {
  appearance:none; border:0; background:#fff; color:var(--ink); cursor:pointer;
  font:650 11px/1 "Segoe UI",system-ui,sans-serif; padding:6px 10px;
}
.pubs-toolbar .seg button.on { background:var(--accent); color:#fff; }
.pubs-toolbar select {
  font:650 12px/1.2 "Segoe UI",system-ui,sans-serif; border:1px solid var(--line);
  border-radius:8px; padding:5px 8px; background:#fff; color:var(--ink);
}
.pubs-list { display:flex; flex-direction:column; gap:8px; max-height:560px; overflow:auto; }
.pub-card {
  border:1px solid var(--line); border-radius:10px; background:#fff; padding:10px 12px;
}
.pub-card .head {
  display:flex; flex-wrap:wrap; gap:6px 10px; align-items:baseline; margin:0 0 6px;
  font-size:12.5px;
}
.pub-card .type {
  font:650 11px/1 "Segoe UI",system-ui,sans-serif; border-radius:999px; padding:3px 8px;
  background:#eef2f6; color:var(--muted);
}
.pub-card .type.rt { background:#f3e8e8; color:#9a3412; }
.pub-card .type.orig { background:#e8f6f5; color:var(--accent); }
.pub-card .eng { font-variant-numeric:tabular-nums; color:var(--muted); font-size:11.5px; }
.pub-card .text {
  white-space:pre-wrap; font-size:13px; line-height:1.45; color:var(--ink); margin:0 0 6px;
}
.pub-card .meta-row {
  display:flex; flex-wrap:wrap; gap:6px; font-size:11.5px; color:var(--muted);
}
.pub-card .match {
  background:#fff7ed; color:#9a3412; border-radius:999px; padding:2px 8px; font-weight:650;
}
.pubs-empty { color:var(--muted); font-size:13px; padding:8px 0; }
.wrap { max-width:1080px; margin:0 auto; padding:16px 14px 56px; }
.tab-panel[hidden] { display:none !important; }
.subtabs { display:flex; flex-wrap:wrap; gap:6px; margin:10px 0 12px; }
.subtab {
  appearance:none; border:1px solid var(--line); background:var(--soft); color:var(--ink);
  font:650 12px/1 "Segoe UI",system-ui,sans-serif; padding:7px 12px; border-radius:999px; cursor:pointer;
}
.subtab.on { background:var(--accent); border-color:var(--accent); color:#fff; }
.subtab.comp-tab { border-style:dashed; }
.subtab.comp-tab.on { border-style:solid; }
.subpanel[hidden] { display:none !important; }
.comp-diag {
  display:flex; flex-wrap:wrap; gap:8px; margin:0 0 12px; align-items:center;
}
.comp-diag .chip { margin:0; }
.comp-brief {
  background:linear-gradient(180deg,#f7fbfb 0%,#fff 70%);
  border:1px solid var(--line); border-radius:12px; padding:12px 14px; margin:0 0 12px;
}
.comp-brief-kpis { display:flex; flex-wrap:wrap; gap:8px; margin:0 0 10px; align-items:center; }
.comp-brief-cols {
  display:grid; grid-template-columns:1fr 1fr; gap:12px;
}
@media (max-width:800px){ .comp-brief-cols { grid-template-columns:1fr; } }
.comp-brief-cols h5 {
  margin:0 0 6px; font-size:11px; text-transform:uppercase; letter-spacing:.04em; color:var(--muted);
}
.comp-brief-cols ol {
  margin:0; padding:0; list-style:none; font-size:13px; line-height:1.45;
}
.comp-brief-cols li {
  display:flex; gap:8px; align-items:baseline; padding:3px 0;
  border-bottom:1px solid #eef2f6;
}
.comp-brief-cols li:last-child { border-bottom:0; }
.comp-brief-cols .rk {
  flex:0 0 1.2em; font-weight:700; color:var(--muted); font-variant-numeric:tabular-nums;
}
.comp-brief-cols .w {
  margin-left:auto; font-variant-numeric:tabular-nums; color:var(--muted); font-size:12px;
}
.comp-nav {
  display:flex; flex-wrap:wrap; gap:6px; margin:0 0 12px;
}
.comp-nav a {
  font:650 11px/1 "Segoe UI",system-ui,sans-serif; color:var(--muted);
  background:var(--soft); border:1px solid var(--line); border-radius:999px;
  padding:5px 10px; text-decoration:none;
}
.comp-nav a:hover { color:var(--accent); border-color:var(--accent); }
.comp-sec { margin:0 0 14px; }
.comp-sec > h4.sec-title {
  margin:0 0 8px; font:600 13px/1.2 "Segoe UI",system-ui,sans-serif;
  color:var(--ink); text-transform:none; letter-spacing:0;
  display:flex; align-items:center; gap:8px;
}
.comp-sec > h4.sec-title .n {
  display:inline-flex; align-items:center; justify-content:center;
  min-width:1.5em; height:1.5em; padding:0 6px; border-radius:6px;
  background:var(--accent); color:#fff; font-size:11px; font-weight:700;
}
.comp-graphs {
  display:grid; grid-template-columns:1fr; gap:12px;
}
.comp-graphs > div { min-width:0; overflow:hidden; }
@media (min-width:900px){
  .comp-graphs { grid-template-columns:1fr 1fr; }
  /* Couplé : A | MID₁ | MID₂ côte à côte (plus de MID₂ seul en pleine largeur) */
  .comp-graphs.has-mid2 { grid-template-columns:repeat(3, minmax(0, 1fr)); }
  .comp-graphs.has-mid2 > div:nth-child(3) { grid-column:auto; }
  .comp-graphs .plot-time { grid-column:1 / -1; }
}
@media (max-width:1100px) and (min-width:900px){
  .comp-graphs.has-mid2 { grid-template-columns:1fr 1fr; }
  .comp-graphs.has-mid2 > div:nth-child(3) { grid-column:1 / -1; }
}
.comp-graphs.who-first .plot-time { order:3; }
.sig-pair { display:grid; grid-template-columns:1fr; gap:14px; }
@media (min-width:1100px){ .sig-pair.dual { grid-template-columns:1fr 1fr; } }
.sig-pane {
  background:var(--card); border:1px solid var(--line); border-radius:12px;
  padding:10px 12px 8px; min-width:0;
}
.sig-pane h5 { margin:0 0 6px; font:600 13px/1.3 Georgia,serif; color:var(--ink); }
.hbar-empty {
  display:flex; align-items:center; justify-content:center; min-height:120px;
  padding:16px; color:var(--muted); font-size:13px; text-align:center;
  background:var(--soft); border-radius:10px; border:1px dashed var(--line);
}
.subtab.comp-tab.weak { opacity:.55; border-style:dashed; }
.comp-weak-banner {
  margin:0 0 10px; padding:8px 12px; border-radius:10px;
  background:#fff7ed; border:1px solid #fed7aa; color:#9a3412; font-size:13px;
}
.comp-analyse {
  margin:0 0 14px; padding:0; border-radius:12px;
  background:#fff; border:1px solid var(--line);
  overflow:hidden; font-size:13.5px; line-height:1.45; color:var(--ink);
}
.comp-analyse .lec-head {
  display:flex; flex-wrap:wrap; gap:8px 12px; align-items:center;
  padding:10px 14px; background:#f3f7f8; border-bottom:1px solid var(--line);
}
.comp-analyse .lec-head .tag {
  margin:0; font:650 10px/1 "Segoe UI",system-ui,sans-serif;
  text-transform:uppercase; letter-spacing:.04em; color:var(--muted);
}
.comp-analyse .lec-head .lec-title {
  font:650 14px/1.25 "Segoe UI",system-ui,sans-serif;
}
.comp-analyse .lec-head .lec-pct {
  margin-left:auto; font:650 12px/1 "Segoe UI",system-ui,sans-serif;
  color:#0f6e6a; background:#e7f3f2; padding:4px 8px; border-radius:999px;
}
.comp-analyse .lec-grid {
  display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr));
  gap:0; border-bottom:1px solid var(--line);
}
.comp-analyse .lec-cell {
  padding:10px 14px; border-right:1px solid var(--line);
  min-width:0;
}
.comp-analyse .lec-cell:last-child { border-right:0; }
.comp-analyse .lec-k {
  display:block; margin:0 0 6px;
  font:650 10px/1 "Segoe UI",system-ui,sans-serif;
  text-transform:uppercase; letter-spacing:.04em; color:var(--muted);
}
.comp-analyse .lec-v { font-size:13px; color:var(--ink); }
.comp-analyse .lec-chips { display:flex; flex-wrap:wrap; gap:5px; }
.comp-analyse .lec-chip {
  display:inline-block; max-width:100%;
  padding:3px 8px; border-radius:8px; background:#f3f7f8;
  border:1px solid #e2e8ee; font-size:12px; line-height:1.35;
  overflow-wrap:anywhere;
}
.comp-analyse .lec-chip .sub {
  display:block; font-size:10px; color:var(--muted); font-weight:500;
}
.comp-analyse .lec-foot {
  padding:10px 14px; background:#fafbfc; font-size:12.5px; color:#3d4a54;
}
.comp-analyse .lec-foot b { color:var(--ink); }
.comp-analyse .lec-foot .no {
  margin-top:6px; padding-top:6px; border-top:1px dashed #e2e8ee;
  color:#7a3b12;
}
.comp-analyse-list { margin:16px 0 0; display:grid; gap:12px; }
.comp-analyse-list > h4 {
  margin:0; font:650 13px/1.3 "Segoe UI",system-ui,sans-serif; color:var(--ink);
}
.comp-analyse .goto-c {
  display:inline-block; margin:0 0 10px 14px; border:0; background:transparent;
  color:var(--accent, #0f6e6a); font:650 12px/1.2 "Segoe UI",system-ui,sans-serif;
  cursor:pointer; padding:0; text-decoration:underline;
}
.mid-sparse-hint {
  margin:0 0 8px; font-size:12px; color:var(--muted);
}
.comp-brief-cols.cols3 { grid-template-columns:1fr 1fr 1fr; }
@media (max-width:1100px){ .comp-brief-cols.cols3 { grid-template-columns:1fr 1fr; } }
@media (max-width:800px){ .comp-brief-cols.cols3 { grid-template-columns:1fr; } }
details.comp-fold {
  border:1px solid var(--line); border-radius:12px; background:#fff;
  margin:0 0 12px; padding:0;
}
details.comp-fold > summary {
  cursor:pointer; list-style:none; padding:10px 14px;
  font:650 13px/1.3 "Segoe UI",system-ui,sans-serif; color:var(--ink);
  display:flex; align-items:center; gap:8px; user-select:none;
}
details.comp-fold > summary::-webkit-details-marker { display:none; }
details.comp-fold > summary::before {
  content:"+"; display:inline-flex; width:1.3em; height:1.3em; align-items:center; justify-content:center;
  border-radius:6px; background:var(--soft); color:var(--muted); font-weight:700; font-size:12px;
}
details.comp-fold[open] > summary::before { content:"–"; }
details.comp-fold > summary .hint {
  margin-left:auto; font-weight:500; font-size:11px; color:var(--muted);
}
details.comp-fold .fold-body { padding:0 14px 14px; }
a.x-link, [data-x-user], a.web-link {
  color:var(--accent2) !important; font-weight:700; text-decoration:underline;
  text-underline-offset:2px; cursor:pointer; pointer-events:auto !important; position:relative; z-index:2;
}
a.x-link:hover, [data-x-user]:hover, a.web-link:hover { color:var(--accent) !important; }
a.web-link { font-weight:600; word-break:break-all; }
.hbar-html { display:flex; flex-direction:column; gap:5px; padding:4px 2px 8px; max-height:480px; overflow:auto; }
.hbar-html .row {
  display:grid; grid-template-columns:minmax(140px,42%) 1fr 52px; gap:8px; align-items:center;
  font-size:12.5px;
}
.hbar-html .row > div:first-child {
  overflow:hidden; text-overflow:ellipsis; white-space:nowrap; min-width:0;
}
.hbar-html .bartrack { background:#edf2f5; border-radius:99px; height:8px; overflow:hidden; }
.hbar-html .barfill { height:100%; border-radius:99px; background:var(--accent); }
.hbar-html .w { font-variant-numeric:tabular-nums; color:var(--muted); text-align:right; }
.x-chips { display:flex; flex-wrap:wrap; gap:6px; margin:8px 0 4px; }
.x-chips a.x-link {
  display:inline-block; background:#eef6f5; padding:3px 9px; border-radius:999px;
  font-size:12px; text-decoration:none;
}
.x-chips a.x-link:hover { background:#d8efed; }
.actor-metrics-wrap {
  overflow:auto; max-height:560px; border:1px solid var(--line); border-radius:10px; margin-top:10px;
}
table.actor-metrics { width:100%; border-collapse:collapse; font-size:12px; min-width:980px; }
table.actor-metrics th, table.actor-metrics td {
  padding:7px 8px; border-bottom:1px solid #eef2f6; text-align:left; vertical-align:top;
}
table.actor-metrics th {
  position:sticky; top:0; background:#f4f8f9; color:var(--muted);
  font-size:10px; text-transform:uppercase; letter-spacing:.04em; z-index:1;
}
table.actor-metrics td.num { font-variant-numeric:tabular-nums; white-space:nowrap; }
table.actor-metrics td.created-at {
  font-variant-numeric:tabular-nums; white-space:nowrap; font-size:11px; color:var(--muted);
}
table.actor-metrics .bio {
  max-width:220px; color:var(--muted); font-size:11.5px; line-height:1.35;
  display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden;
}
table.actor-metrics .toplist { margin:0; padding:0; list-style:none; line-height:1.35; }
table.actor-metrics .toplist li { white-space:nowrap; }
.behavior-tops {
  display:grid; grid-template-columns:repeat(4,1fr); gap:10px;
  margin:10px 0 4px; padding:12px; background:var(--soft);
  border:1px solid var(--line); border-radius:12px;
}
@media (max-width:980px){ .behavior-tops { grid-template-columns:1fr 1fr; } }
.behavior-tops .col h5 {
  margin:0 0 6px; font-size:11px; text-transform:uppercase; letter-spacing:.04em; color:var(--muted);
}
.behavior-tops ul { margin:0; padding:0; list-style:none; font-size:12.5px; line-height:1.4; }
.behavior-tops li { margin:0 0 3px; }
.behavior-tops .meta { grid-column:1/-1; font-size:12px; color:var(--muted); margin:0; }
.sig-block {
  background:var(--card); border:1px solid var(--line); border-radius:12px;
  padding:12px 14px; margin:14px 0 8px;
}
.sig-block h4 { margin:0 0 2px; font:600 15px/1.3 Georgia,serif; color:var(--ink); }
.sig-block .sig-sub { margin:0 0 8px; color:var(--muted); font-size:12px; }
.plot.sig-plot { height:420px; border:1px solid var(--line); border-radius:10px; background:#fbfcfd; }
.plot.net-plot { height:460px; border:1px solid var(--line); border-radius:14px; background:linear-gradient(165deg,#f7faf9 0%,#f3f6f8 100%); }
.net-pair { display:grid; grid-template-columns:1fr; gap:14px; }
@media (min-width:980px){
  .net-pair.dual { grid-template-columns:1fr 1fr; }
}
.net-pane {
  background:var(--card); border:1px solid var(--line); border-radius:14px;
  padding:10px 12px 8px; min-width:0;
}
.net-pane h5 {
  margin:0 0 6px; font:600 13px/1.3 Georgia,serif; color:var(--ink);
  letter-spacing:.01em;
}
.net-legend {
  display:flex; flex-wrap:wrap; gap:10px 16px; align-items:center;
  margin:0 0 8px; font-size:12px; color:var(--muted);
}
.net-legend .sw {
  display:inline-block; width:18px; height:3px; border-radius:2px; margin-right:6px; vertical-align:middle;
}
.net-legend .dot {
  display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:6px; vertical-align:middle;
}
.hero {
  background:var(--card); border:1px solid var(--line); border-radius:14px;
  padding:18px 20px; margin-bottom:16px;
}
.hero h2 { margin:0 0 8px; font:600 22px/1.25 Georgia,serif; }
.hero p { margin:0 0 10px; color:var(--muted); max-width:900px; }
.pills { display:flex; flex-wrap:wrap; gap:8px; }
.pill {
  background:var(--soft); border:1px solid var(--line); border-radius:999px;
  padding:4px 11px; font-size:12px;
}
.pill b { color:var(--accent); }
.grid2 { display:grid; grid-template-columns:1.1fr .9fr; gap:14px; }
.grid3 { display:grid; grid-template-columns:repeat(3,1fr); gap:12px; }
@media (max-width:980px){ .grid2,.grid3 { grid-template-columns:1fr; } }
.panel {
  background:var(--card); border:1px solid var(--line); border-radius:12px;
  padding:12px 14px; margin-bottom:14px;
}
.panel h3 { margin:0 0 8px; font-size:15px; }
.panel h4 { margin:12px 0 6px; font-size:13px; color:var(--muted); text-transform:uppercase; letter-spacing:.04em; }
.kpi { display:grid; grid-template-columns:repeat(4,1fr); gap:10px; margin:10px 0 4px; }
@media (max-width:800px){ .kpi { grid-template-columns:1fr 1fr; } }
.kpi .box {
  background:var(--soft); border:1px solid var(--line); border-radius:10px; padding:10px 12px;
}
.kpi .box .v { font:650 22px/1.1 Georgia,serif; color:var(--accent); }
.kpi .box .l { font-size:11px; color:var(--muted); text-transform:uppercase; letter-spacing:.05em; margin-top:4px; }
.plot { width:100%; height:320px; }
.plot.tall { height:380px; }
.plot.sm { height:260px; }
.cap { color:var(--muted); font-size:12px; margin:4px 0 0; }
table { width:100%; border-collapse:collapse; font-size:13px; }
th { text-align:left; color:var(--muted); font-size:11px; text-transform:uppercase;
  letter-spacing:.05em; padding:6px 8px; border-bottom:1px solid var(--line); }
td { padding:6px 8px; border-bottom:1px solid #eef2f6; vertical-align:top; }
tr:hover td { background:#f7fafb; }
.barwrap { background:#edf2f5; border-radius:99px; height:7px; overflow:hidden; min-width:60px; }
.bar { height:100%; background:var(--accent); border-radius:99px; }
.wnum { font-variant-numeric:tabular-nums; color:var(--muted); text-align:right; width:52px; }
.section-mod { margin:0; }
.chip {
  display:inline-block; background:#d8efed; color:var(--accent); font-weight:650;
  font-size:12px; border-radius:999px; padding:3px 10px; margin-right:6px;
}
.label-list { margin:0; padding-left:1.2em; color:var(--muted); font-size:13px; }
.label-list li { margin:3px 0; }
.footer {
  margin-top:24px; padding:14px; color:var(--muted); font-size:12px; text-align:center;
}
.mod-banner {
  display:flex; flex-direction:column; gap:8px;
  margin:0 0 12px; padding-bottom:12px; border-bottom:1px solid var(--line);
}
.mod-banner .modes-formula {
  font:700 15px/1.35 ui-monospace,Consolas,monospace;
  background:#14323f; color:#e8f6f5; padding:10px 14px; border-radius:10px;
  letter-spacing:.01em;
}
.mod-banner .modes-formula .op { color:#7eb8b4; margin:0 .15em; font-weight:800; }
.mod-banner .row { display:flex; flex-wrap:wrap; gap:8px 14px; align-items:baseline; }
.mod-banner .code {
  font:650 12px/1.1 ui-monospace,Consolas,monospace; color:var(--muted);
  background:var(--soft); padding:3px 8px; border-radius:6px;
}
.mod-banner .title { font:600 18px/1.25 Georgia,serif; }
.mod-banner .hint { color:var(--muted); font-size:13px; flex:1 1 220px; }
.schema {
  display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:center;
  margin:12px 0; padding:14px; background:var(--soft); border:1px dashed var(--line); border-radius:12px;
}
.schema .cube {
  min-width:108px; text-align:center; padding:10px 12px; border-radius:10px;
  border:2px solid var(--accent); background:#fff; font-size:13px; font-weight:650;
}
.schema .cube small { display:block; font-weight:500; color:var(--muted); font-size:11px; margin-top:4px; }
.schema .cube.mid { border-color:var(--accent2); }
.schema .cube.time { border-color:#9a3412; }
.schema .cube.shared { border-color:#5b4b8a; background:#f5f2fa; }
.schema .op { font-size:22px; color:var(--muted); font-weight:700; }
.schema .plus { font-size:14px; color:var(--muted); font-weight:650; padding:0 4px; }
.cfg-grid { display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-top:12px; }
@media (max-width:900px){ .cfg-grid { grid-template-columns:1fr; } }
.cfg-card {
  border:1px solid var(--line); border-radius:10px; padding:12px 14px; background:#fff;
}
.cfg-card h4 { margin:0 0 6px; font-size:14px; }
.cfg-card code { font-size:12px; background:var(--soft); padding:1px 6px; border-radius:4px; }
.cfg-card .modes { font-family:ui-monospace,Consolas,monospace; font-size:12.5px;
  background:#14323f; color:#e8f6f5; padding:8px 10px; border-radius:8px; margin:8px 0; }
.cfg-card p { margin:0; color:var(--muted); font-size:13px; }
</style>
</head>
<body>
<div class="topbar">
  <div class="topbar-row">
    <h1>HEAT · Rapport CP multi-tenseurs</h1>
    <div class="grain-toggle" id="grainToggle" role="group" aria-label="Granularité temporelle" hidden>
      <button type="button" data-grain="day" class="on">Jour</button>
      <button type="button" data-grain="hour">Heure</button>
    </div>
    <button type="button" class="help-btn" id="helpBtn" title="Comment est construite la décomposition ?" aria-label="Aide méthode">?</button>
    <a class="ext" href="index.html">Explorateur</a>
  </div>
  <div class="nav-compact">
    <div class="fam-row" id="famRow" aria-label="Familles de tenseurs"></div>
    <div class="tabbar" id="tabbar" role="tablist" aria-label="Tenseurs"></div>
  </div>
  <!-- conservés pour compat JS ; masqués en CSS -->
  <div class="grain-label grain-hour">Temporalité horaire</div>
  <div class="fam-row" id="famRowHour" aria-label="Familles de tenseurs (heure)"></div>
  <div class="tabbar" id="tabbarHour" role="tablist" aria-label="Tenseurs heure"></div>
</div>
<div class="wrap">
  <section class="hero tab-panel" id="panel-synthese" data-tab="synthese" role="tabpanel">
    <h2>Rapport de décompositions — corpus canicule</h2>
    <p id="heroBlurb">Choisissez un onglet tenseur en haut pour lire les acteurs révélés, leurs comportements
       et les objets MID agrégés. Les onglets « Configs » et « Vue d’ensemble » situent les constructions.</p>
    <div class="pills" id="metaPills"></div>
  </section>

  <section class="panel tab-panel" id="panel-configs" data-tab="configs" role="tabpanel" hidden>
    <div id="configsBody"></div>
  </section>

  <section class="panel tab-panel" id="panel-help" data-tab="help" role="tabpanel" hidden>
    <div class="help-box" id="helpBody"></div>
  </section>

  <section class="panel tab-panel" id="panel-overview" data-tab="overview" role="tabpanel" hidden>
    <h3>Vue d’ensemble — qui chaque tenseur met en avant</h3>
    <p class="cap">Top comptes (Σ poids CP) et top objets MID agrégés. Cliquez une ligne ou un onglet tenseur pour le détail.</p>
    <div id="chartDims" class="plot"></div>
    <p class="cap"><b>Taille</b> — effectifs users vs objets mid (échelle du tenseur, pas un « score »).</p>
    <table id="overviewTable"><thead><tr>
      <th>Tenseur (A × B × C)</th><th>Facteur A</th><th>Facteur B</th><th>Facteur C</th>
      <th>Top A (Σ |A|)</th><th>Top B (Σ |B|)</th>
    </tr></thead><tbody></tbody></table>
  </section>

  <div id="modalites"></div>

  <p class="footer">Généré par <code>build_rapport.py</code> · explorateur interactif : <a href="index.html">index.html</a></p>
</div>

<script src="data.js"></script>
<script>
const DATA = window.HEAT_CP;
const DATA_HOUR = window.HEAT_CP_HOUR || null;
const HAS_HOUR = !!(DATA_HOUR && Array.isArray(DATA_HOUR.modalities) && DATA_HOUR.modalities.length);
const COLORS = ["#0f6e6a","#1f4e79","#9a3412","#5b4b8a","#2f6b3a","#a15c00","#0e7490","#7f1d1d"];
const fmt = n => Number(n).toLocaleString("fr-FR");
const rankedDay = [...(DATA.modalities||[])];
const rankedHour = HAS_HOUR ? [...DATA_HOUR.modalities] : [];
let ranked = rankedDay;
const painted = new Set();
const subView = {}; // key -> temps|cN|diag
let activeGrain = "day"; // day | hour
let activeFam = "meta";
let activeFamHour = "objets";

const TAB_SHORT = {
  uut: "Cibles RT", uurlt: "URLs", uudom: "Domaines", uht: "Hashtags",
  ubigram: "N-grammes", uemb: "Embeddings", utrigram: "Trigrammes",
  ubigram_orig: "N-grammes hors RT", uemb_orig: "Embeddings hors RT",
  utrigram_orig: "Trigrammes hors RT",
  uurlt_orig: "URLs hors RT", uudom_orig: "Domaines hors RT", uht_orig: "Hashtags hors RT",
  ucort: "Pub. cible co-RT", ucd: "Création compte",
  ucdrt: "Création × RT", ucdng: "Création × n-grammes",
  ubio: "Bio n-grammes", ubio_ht: "Bio hashtags", uname: "Display name",
  umed_orig: "Média hors RT", umedurl_orig: "URL média hors RT",
  coupled_ubigram_uurlt: "A · n-gr. hors RT ∥ URL",
  coupled_cort_ubigram_orig: "B · n-gr. hors RT ∥ co-RT",
  coupled_ucort_uurlt_orig: "C · co-RT ∥ URL hors RT",
  coupled_umed_ubigram_orig: "D · média ∥ n-gr. hors RT",
  coupled_ucd_ubio: "E · création ∥ bio",
  coupled_uurlt_ucort: "F · URL ∥ co-RT",
  coupled_uht_umed_orig: "G · hashtag ∥ média",
  coupled_cort_utrigram_orig: "co-RT ∥ tri. hors RT",
  coupled_ucd_uut: "création ∥ RT", coupled_ucd_ucort: "création ∥ co-RT",
  coupled_ubio_ucort: "bio ∥ co-RT", coupled_umed_ucort: "média ∥ co-RT",
  coupled_uut_uurlt: "RT ∥ URL", coupled_uut_ubigram: "RT ∥ n-gr. hors RT",
  uhturl: "u × ht × URL", ungurl: "u × n-gr. × URL", uhturt: "u × ht × RT",
  hturlt: "ht × URL × t", ngurlt: "n-gr. × URL × t", nghtt: "n-gr. × ht × t",
};
const FAMILIES = [
  { id:"meta", label:"Méta", keys:["synthese","configs","help","overview"] },
  { id:"objets", label:"Objets (RT inclus)", keys:["uut","uurlt","uudom","uht","ubigram","uemb","utrigram"] },
  { id:"horsrt", label:"Hors RT", keys:["uurlt_orig","uudom_orig","uht_orig","ubigram_orig","uemb_orig","utrigram_orig","ucort","umed_orig","umedurl_orig"] },
  { id:"profil", label:"Profil", keys:["ucd","ucdrt","ucdng","ubio","ubio_ht","uname"] },
  { id:"altaxes", label:"Sans user / temps", keys:["uhturl","ungurl","uhturt","hturlt","ngurlt","nghtt"] },
  { id:"couples", label:"Couplés", keys:null },
];

function esc(s){
  return String(s??"").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c]));
}
function shortLabel(key){ return TAB_SHORT[key] || key; }

/** Handle X (@name) → lien profil ; sinon texte échappé. */
function xHandle(label){
  let s = String(label ?? "").trim().replace(/[\u200b-\u200d\ufeff]/g, "");
  // accepte "@user", "user", ou préfixe "@user · …"
  let m = s.match(/^@([A-Za-z0-9_]{1,50})\b/);
  if (m) return m[1];
  m = s.match(/^([A-Za-z0-9_]{1,50})$/);
  return m ? m[1] : null;
}
function xUrl(handle){
  return "https://x.com/" + encodeURIComponent(handle);
}
function xLink(label){
  const h = xHandle(label);
  if (!h) return esc(label);
  return `<a class="x-link" data-x-user="${esc(h)}" href="${xUrl(h)}" target="_blank" rel="noopener noreferrer">@${esc(h)}</a>`;
}
function xLinkList(labels, sep=", "){
  return (labels||[]).map(xLink).join(sep) || "—";
}
function openX(handleOrLabel){
  const h = xHandle(handleOrLabel) || (String(handleOrLabel||"").match(/^[A-Za-z0-9_]{1,50}$/) ? handleOrLabel : null);
  if (!h) return false;
  window.open(xUrl(h), "_blank", "noopener,noreferrer");
  return true;
}
/** Domaine ou URL normalisée (host[/path]) → lien https. */
function looksLikeWeb(label){
  const s = String(label ?? "").trim();
  if (!s || s.startsWith("@") || s.startsWith("#")) return false;
  if (/^https?:\/\//i.test(s)) return true;
  return /^[a-z0-9]([a-z0-9.-]*[a-z0-9])?\.[a-z]{2,}([/:?#].*)?$/i.test(s);
}
function webHref(label){
  const s = String(label ?? "").trim();
  if (/^https?:\/\//i.test(s)) return s;
  return "https://" + s.replace(/^\/+/, "");
}
function webLink(label){
  if (!looksLikeWeb(label)) return esc(label);
  const href = webHref(label);
  return `<a class="web-link" href="${esc(href)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>`;
}
function entityLink(label){
  if (xHandle(label)) return xLink(label);
  if (looksLikeWeb(label)) return webLink(label);
  return esc(label);
}
// openX : clics Plotly réseau ; webLink/xLink : href natifs.

function tensorModes(m){
  if (m && m.modes) return m.modes;
  const key = typeof m === "string" ? m : (m?.key || "");
  const t = (DATA.meta && (DATA.meta.time_bin_fr || DATA.meta.time_bin)) || "temps";
  const MODES = {
    uut: `émetteur × cible RT × ${t}`,
    uurlt: `émetteur × URL × ${t}`,
    uudom: `émetteur × domaine × ${t}`,
    uht: `émetteur × hashtag × ${t}`,
    ubigram: `émetteur × n-gramme × ${t}`,
    uemb: `émetteur × cluster embedding × ${t}`,
    utrigram: `émetteur × trigramme × ${t}`,
    ubigram_orig: `émetteur × n-gramme (hors RT) × ${t}`,
    uemb_orig: `émetteur × cluster embedding (hors RT) × ${t}`,
    utrigram_orig: `émetteur × trigramme (hors RT) × ${t}`,
    uurlt_orig: `émetteur × URL (hors RT) × ${t}`,
    uudom_orig: `émetteur × domaine (hors RT) × ${t}`,
    uht_orig: `émetteur × hashtag (hors RT) × ${t}`,
    ucort: `émetteur × publication cible co-RT × ${t}`,
    ucd: `émetteur × jour création × ${t}`,
    ucdrt: `émetteur × jour création × cible RT`,
    ucdng: `émetteur × jour création × n-gramme`,
    ubio: `émetteur × n-gramme bio × ${t}`,
    ubio_ht: `émetteur × hashtag bio × ${t}`,
    uname: `émetteur × token display name × ${t}`,
    umed_orig: `émetteur × type média (hors RT) × ${t}`,
    umedurl_orig: `émetteur × URL média (hors RT) × ${t}`,
    coupled_uut_uurlt: `(émetteur × URL × ${t})  ∥  (émetteur × cible RT × ${t})`,
    coupled_uut_ubigram: `(émetteur × n-gramme hors RT × ${t})  ∥  (émetteur × cible RT × ${t})`,
    coupled_cort_ubigram_orig: `(émetteur × n-gramme hors RT × ${t})  ∥  (émetteur × publication cible co-RT × ${t})`,
    coupled_cort_utrigram_orig: `(émetteur × trigramme hors RT × ${t})  ∥  (émetteur × publication cible co-RT × ${t})`,
    coupled_ucd_uut: `(émetteur × jour création × ${t})  ∥  (émetteur × cible RT × ${t})`,
    coupled_ucd_ucort: `(émetteur × jour création × ${t})  ∥  (émetteur × publication cible co-RT × ${t})`,
    coupled_ubio_ucort: `(émetteur × n-gramme bio × ${t})  ∥  (émetteur × publication cible co-RT × ${t})`,
    coupled_umed_ucort: `(émetteur × type média hors RT × ${t})  ∥  (émetteur × publication cible co-RT × ${t})`,
    coupled_umed_ubigram_orig: `(émetteur × type média hors RT × ${t})  ∥  (émetteur × n-gramme hors RT × ${t})`,
    coupled_ubigram_uurlt: `(émetteur × n-gramme hors RT × ${t})  ∥  (émetteur × URL × ${t})`,
    coupled_ucort_uurlt_orig: `(émetteur × publication cible co-RT × ${t})  ∥  (émetteur × URL (hors RT) × ${t})`,
    coupled_ucd_ubio: `(émetteur × jour création × ${t})  ∥  (émetteur × n-gramme bio × ${t})`,
    coupled_uurlt_ucort: `(émetteur × URL × ${t})  ∥  (émetteur × publication cible co-RT × ${t})`,
    coupled_uht_umed_orig: `(émetteur × hashtag × ${t})  ∥  (émetteur × type média (hors RT) × ${t})`,
    uhturl: `émetteur × hashtag × URL`,
    ungurl: `émetteur × n-gramme × URL`,
    uhturt: `émetteur × hashtag × cible RT`,
    hturlt: `hashtag × URL × ${t}`,
    ngurlt: `n-gramme × URL × ${t}`,
    nghtt: `n-gramme × hashtag × ${t}`,
  };
  return MODES[key] || shortLabel(key);
}

function formatModesHtml(modesStr){
  return esc(modesStr).replace(/×/g, '<span class="op">×</span>').replace(/∥/g, '<span class="op">∥</span>');
}

/** Libellés des 3 facteurs CP (A×B×C) selon la config — jamais forcer « Acteurs/Temps ». */
const NO_USER_KEYS = new Set(["hturlt","ngurlt","nghtt"]);
const NO_TIME_KEYS = new Set(["ucdrt","ucdng","uhturl","ungurl","uhturt"]);
function axisMeta(m){
  const key = m?.key || "";
  const tlab = ((DATA.meta||{}).time_bin_fr || (DATA.meta||{}).time_bin || "temps");
  const hasUsers = (m.has_users != null) ? !!m.has_users : !NO_USER_KEYS.has(key);
  const hasTime = (m.has_time != null) ? !!m.has_time : !NO_TIME_KEYS.has(key);
  const mode0Fallback = {
    hturlt: "Hashtags", ngurlt: "N-grammes", nghtt: "N-grammes",
  };
  const mode2Fallback = {
    ucdrt: "Cibles RT", ucdng: "N-grammes",
    uhturl: "URLs", ungurl: "URLs", uhturt: "Cibles RT",
  };
  const mode0 = m.mode0_label
    || (hasUsers ? "Émetteurs" : (mode0Fallback[key] || "Facteur A"));
  const mode1 = m.mid_label || "Objets (facteur B)";
  let mode2 = m.mode2_label || null;
  if (!mode2) {
    if (!hasTime) {
      const raw = m.mid2_label || mode2Fallback[key] || "Facteur C";
      mode2 = String(raw).replace(/\s*\(mode 3\)\s*$/i, "").replace(/\s*\(facteur C\)\s*$/i, "");
    } else {
      mode2 = String(tlab).charAt(0).toUpperCase() + String(tlab).slice(1);
    }
  }
  return { hasUsers, hasTime, mode0, mode1, mode2, tlab };
}

const CFG_BLURBS = {
  uut: "Qui retweete qui, quand. Lit les hubs d’attention (cibles) et leurs amplifiers.",
  uurlt: "Qui partage quel lien. Diffusion d’objets documentaires / media précis.",
  uudom: "Comme uurlt au niveau du site (bfmtv.com…). Familles de sources.",
  uht: "Qui utilise quels tags. Cadres lexicaux de campagne / collectifs.",
  ubigram: "MID = n-grammes candidats (n=3..4, PMI + longest-match). Sync lexicale.",
  uemb: "MID = clusters KMeans sur embeddings MiniLM (paraphrase-multilingual) — pendant sémantique des n-grammes.",
  utrigram: "MID = trigramme (3 lemmes) : formules copiées, plus spécifiques.",
  ubigram_orig: "N-grammes candidats (≥trigramme) sur tweets propres seulement (hors RT).",
  uemb_orig: "Clusters embedding sur tweets propres seulement (hors RT).",
  utrigram_orig: "Trigrammes sur tweets propres seulement (hors RT).",
  uurlt_orig: "URLs en publication propre seulement (hors RT).",
  uudom_orig: "Domaines d’URL en publication propre seulement (hors RT).",
  uht_orig: "Hashtags en publication propre seulement (hors RT).",
  ucort: "MID = publication originale relayée (publication cible co-RT). ≠ cible-auteur uut.",
  umed_orig: "Types média (photo/video/gif) sur tweets propres.",
  umedurl_orig: "URLs de médias attachés, hors retweet.",
  ucd: "Jour de création du compte (snowflake, YYYY-MM-DD) × activité.",
  ucdrt: "Émetteur × jour de création × cible RT (sans bin d’activité).",
  ucdng: "Émetteur × jour de création × n-gramme lemmatisé (sans bin d’activité).",
  ubio: "N-grammes bio candidats (n=3..4, PMI + longest-match) × activité.",
  ubio_ht: "Hashtags de bio × activité.",
  uname: "Tokens du display name × activité.",
  coupled_ubigram_uurlt: "A · N-gramme hors RT × URL — USER commun (bras lexical = pubs propres).",
  coupled_cort_ubigram_orig: "B · N-gramme × co-RT — production lexicale propre ∥ co-retweet.",
  coupled_ucort_uurlt_orig: "C · bras co-RT × URL hors RT du triptyque Co-RT × co-URL × co-texte.",
  coupled_umed_ubigram_orig: "D · Comportement × n-gramme — média hors RT ∥ n-grammes hors RT.",
  coupled_ucd_ubio: "E · Activité × profil — jours de création ∥ n-grammes bio.",
  coupled_uurlt_ucort: "F · Ressource × synchronisation — URL ∥ co-RT.",
  coupled_uht_umed_orig: "G · Frame × type de tweet — hashtag ∥ type média hors RT.",
  coupled_cort_utrigram_orig: "Trigrammes hors RT ∥ co-retweet (USER commun).",
  coupled_ucd_uut: "Jours de création ∥ cibles RT (USER commun).",
  coupled_ucd_ucort: "Jours de création ∥ co-RT (USER commun).",
  coupled_ubio_ucort: "N-grammes bio candidats ∥ co-RT (USER commun).",
  coupled_umed_ucort: "Types média hors RT ∥ co-RT (USER commun).",
  coupled_uut_uurlt: "URL ∥ RT-cible (USER commun).",
  coupled_uut_ubigram: "N-grammes hors RT ∥ RT-cible (USER commun).",
  uhturl: "Sans temps — co-occurrence hashtag↔URL par émetteur.",
  ungurl: "Sans temps — co-occurrence n-gramme↔URL par émetteur.",
  uhturt: "Sans temps — hashtags des RT × cibles.",
  hturlt: "Sans users — hashtag × URL × temps (objets croisés).",
  ngurlt: "Sans users — n-gramme × URL × temps.",
  nghtt: "Sans users — n-gramme × hashtag × temps.",
};

function cfgCard(key, title){
  return `<div class="cfg-card">
    <h4><code>${esc(key)}</code>${title?` — ${esc(title)}`:""}</h4>
    <div class="modes">${formatModesHtml(tensorModes(key))}</div>
    <p>${esc(CFG_BLURBS[key]||"")}</p>
  </div>`;
}

function buildHelpPanel(){
  const el = document.getElementById("helpBody");
  if (!el) return;
  const backend = (DATA.meta || {}).backend || "mulot";
  const algo = (DATA.meta || {}).algo || "MuLOT";
  el.innerHTML = `
    <h3>Comment la décomposition (couplée) est construite</h3>
    <p>Les facteurs de ce rapport sont produits par un <b>wrap Python</b> de la bibliothèque Scala
       <a href="https://github.com/AnnabelleGillet/MuLOT" target="_blank" rel="noopener">AnnabelleGillet/MuLOT</a>
       (ALS CP + CoupledALS), pas par l’ancien CP NumPy maison.
       Backend actif : <code>${esc(backend)}</code> · <code>${esc(algo)}</code>.</p>

    <h4>1 · Tenseur simple (CP-ALS)</h4>
    <div class="schema" aria-label="Schéma CP">
      <div class="cube">USER</div><div class="op">×</div>
      <div class="cube mid">MID</div><div class="op">×</div>
      <div class="cube time">TEMPS</div>
      <div class="plus">→ log1p(count) → MuLOT <code>ALS</code></div>
    </div>
    <ol class="help-steps">
      <li>Cube creux exporté en CSV (<code>tensor_&lt;clé&gt;.csv</code>), valeurs déjà en <code>log1p</code>.</li>
      <li>Appel Scala <code>mulot.local.tensordecomposition.cp.ALS(tensor, rank)</code>
          (jar <code>MuLOT-local-assembly</code>), options <code>withMaxIterations</code> / FMS.</li>
      <li>Résultat Kruskal : matrices facteurs normalisées + vecteur <b>λ</b> (lambdas).</li>
      <li>Export explicite <code>entity,rank,value</code> + <code>lambdas.csv</code> → payload HTML.</li>
      <li><b>% du signal</b> d’une composante C<sub>r</sub> =
          |λ<sub>r</sub>| / Σ<sub>j</sub>|λ<sub>j</sub>| × 100.</li>
    </ol>

    <h4>2 · Décomposition couplée (CoupledALS)</h4>
    <p>Deux cubes qui partagent le mode <b>USER</b> — comme l’exemple MuLOT
       <code>CoupledDimension(..., Map(0→0))</code> (MID et temps de chaque bras restent libres) :</p>
    <div class="schema" aria-label="Schéma CoupledALS">
      <div class="cube mid">MID₁</div><div class="op">×</div>
      <div class="cube shared">USER</div><div class="op">×</div>
      <div class="cube time">T₁</div>
      <div class="plus">∥</div>
      <div class="cube mid">MID₂</div><div class="op">×</div>
      <div class="cube shared">USER</div><div class="op">×</div>
      <div class="cube time">T₂</div>
    </div>
    <ol class="help-steps">
      <li>Intersection des utilisateurs des deux tenseurs (pool commun).</li>
      <li>MuLOT <code>CoupledALS(Array(t1,t2), rank, Array(CoupledDimension(t1,t2, Map(0→0))))</code>
          — couplage dim&nbsp;0 (USER), algorithme De Lathauwer (README MuLOT).</li>
      <li>Une seule série de λ ; facteur USER aligné ; MID₁/MID₂ et T₁/T₂ propres à chaque bras.</li>
      <li>Wrap HEAT : <code>mulot_backend.py</code> →
          <code>coupled_*_t1/t2_*_explicit.csv</code> + <code>*_lambdas.csv</code>.</li>
      <li>Exemple A : <code>coupled_ubigram_uurlt</code> =
          (émetteur × n-gramme × temps) ∥ (émetteur × URL × temps).</li>
    </ol>

    <h4>3 · Ce que ce n’est pas</h4>
    <ul class="help-steps">
      <li>Pas une preuve unitaire de bot : croisement 297 / Quaderny ≠ détection autonome.</li>
      <li>Pas Tucker / HOOI ici : uniquement CP / CoupledALS.</li>
      <li>Le fallback <code>--backend python</code> n’est utilisé que si Java/scala-cli manquent.</li>
    </ul>

    <p class="cite">Gillet, Leclercq &amp; Cullot — MuLOT (ADBIS 2021 ; Information Systems 2023).
       Code : <a href="https://github.com/AnnabelleGillet/MuLOT" target="_blank" rel="noopener">github.com/AnnabelleGillet/MuLOT</a>
       · wrap local <code>heat_cp_explorer/mulot_backend.py</code>.</p>
  `;
}
function buildConfigsPanel(){
  const t = DATA.meta.time_bin_fr || DATA.meta.time_bin || "temps";
  const tUp = String(t).toUpperCase();
  const el = document.getElementById("configsBody");
  if (!el) return;
  const groups = [
    { h:"Objets (RT inclus)", keys:["uut","uurlt","uudom","uht","ubigram","uemb","utrigram"] },
    { h:"Hors RT — production propre (et co-RT)",
      keys:["uurlt_orig","uudom_orig","uht_orig","ubigram_orig","uemb_orig","utrigram_orig","ucort","umed_orig","umedurl_orig"] },
    { h:"Profils — bio & date de création",
      keys:["ucd","ucdrt","ucdng","ubio","ubio_ht","uname"] },
    { h:"Axes alternatifs — sans temps (u×o×o) ou sans users (o×o×t)",
      keys:["uhturl","ungurl","uhturt","hturlt","ngurlt","nghtt"] },
    { h:"Configs couplées — deux tenseurs, USER commun (∥)",
      keys: rankedDay.filter(m=>m.key.startsWith("coupled")).map(m=>m.key) },
  ];
  let html = `
    <h3>En quoi consiste chaque configuration de tenseur ?</h3>
    <p>Les configs classiques sont un <b>cube 3D creux</b> : une case = un triplet
       <em>(émetteur, objet, ${esc(t)})</em> avec valeur = <code>log1p(count)</code>.
       Variantes <b>sans temps</b> (émetteur × objet₁ × objet₂) et <b>sans users</b>
       (objet₁ × objet₂ × ${esc(t)}) complètent le panorama.
       CP découpe chaque cube en <b>R régimes</b>.</p>
    <div class="schema" aria-label="Schéma tenseur générique">
      <div class="cube">USER<small>émetteur</small></div>
      <div class="op">×</div>
      <div class="cube mid">MID<small>objet</small></div>
      <div class="op">×</div>
      <div class="cube time">${esc(tUp)}<small>quand (bin ${esc(t)})</small></div>
      <div class="plus">→ log1p(count)</div>
    </div>
    <p class="cap" style="text-align:center;margin-top:0">
      Schéma <b>a × b × c</b> — seule la nature du MID change d’une config à l’autre.
      Les clés techniques (<code>utrigram_orig</code>…) ne sont que des identifiants de fichier.
    </p>`;
  for (const g of groups){
    if (g.h) html += `<h4 style="margin:16px 0 8px">${esc(g.h)}</h4>`;
    if (g.h && g.h.startsWith("Profils")){
      html += `<p>Création = <b>snowflake</b> du <code>user_id</code> ; bios = caches / scrape fxtwitter.</p>`;
    }
    if (g.h && g.h.startsWith("Configs couplées")){
      html += `<p>Deux cubes + facteur USER partagé (CoupledALS MuLOT <code>Map(0→0)</code>) ; MID₁/MID₂ et T₁/T₂ libres.</p>
        <div class="schema" aria-label="Schéma couplage">
          <div class="cube mid">MID₁</div><div class="op">×</div>
          <div class="cube shared">USER</div><div class="op">×</div>
          <div class="cube time">${esc(tUp)}₁</div>
          <div class="plus">∥</div>
          <div class="cube mid">MID₂</div><div class="op">×</div>
          <div class="cube shared">USER</div><div class="op">×</div>
          <div class="cube time">${esc(tUp)}₂</div>
        </div>`;
    }
    const keys = (g.keys||[]).filter(k => rankedDay.some(m => m.key===k) || CFG_BLURBS[k]);
    if (!keys.length) continue;
    html += `<div class="cfg-grid">${keys.map(k => cfgCard(k, shortLabel(k))).join("")}</div>`;
  }
  el.innerHTML = html;
}
function tabKey(tabId){
  if (!tabId.startsWith("mod-")) return null;
  if (tabId.startsWith("mod-hour-")) return tabId.slice(9);
  return tabId.slice(4);
}
function domKey(grain, key){
  return grain === "hour" ? "hour-" + key : key;
}
function poolOf(grain){
  return grain === "hour" ? rankedHour : rankedDay;
}
function famOf(tabId){
  if (tabId === "help" || tabId === "synthese" || tabId === "configs" || tabId === "overview") return "meta";
  if (!tabId.startsWith("mod-")) return "meta";
  const key = tabKey(tabId);
  for (const f of FAMILIES) {
    if (f.id === "couples" || f.id === "meta") continue;
    if (f.keys && f.keys.includes(key)) return f.id;
  }
  if (key && key.startsWith("coupled")) return "couples";
  return "objets";
}
function keysInFam(fid, grain="day"){
  const pool = grain === "hour" ? rankedHour : rankedDay;
  if (fid === "meta") return [];
  if (fid === "couples") return pool.filter(m => m.key.startsWith("coupled")).map(m => m.key);
  const f = FAMILIES.find(x => x.id === fid);
  const want = new Set(f?.keys || []);
  return pool.filter(m => want.has(m.key)).map(m => m.key);
}
function setGrain(grain){
  activeGrain = grain;
  ranked = grain === "hour" ? rankedHour : rankedDay;
  document.querySelector(".topbar")?.classList.toggle("hour-active", grain === "hour");
}

function fillMeta(){
  const m = DATA.meta || {};
  const tlab = m.time_bin_fr || m.time_bin || "temps";
  document.getElementById("metaPills").innerHTML = [
    ["Corpus", m.corpus], ["Fenêtre", m.window],
    ["Pool", (m.n_pool||"—")+" comptes"+(m.min_user_tweets!=null?` (≥${m.min_user_tweets} pubs)`:"")],
    ["Temps", tlab], ["Rang", "R="+m.rank], ["Lemmes", m.lemma], ["Algo", m.algo],
  ].map(([k,v]) => `<span class="pill"><b>${esc(k)}</b> ${esc(v)}</span>`).join("");
  document.getElementById("heroBlurb").innerHTML =
    `Lecture rapide : famille → tenseur → <b>Temps</b> (phrases C1…CR + courbe) puis onglets <b>C1…CR</b> (détail). ` +
    `L’onglet Homogénéité / diag jauge la similarité des composantes. Bin = <b>${esc(tlab)}</b>.`;
}

function currentFamId(){
  return activeGrain === "hour" ? activeFamHour : activeFam;
}
function setCurrentFam(fid){
  if (activeGrain === "hour") activeFamHour = fid;
  else activeFam = fid;
}
function buildTabbar(){
  const gt = document.getElementById("grainToggle");
  if (gt) {
    gt.hidden = !HAS_HOUR;
    gt.querySelectorAll("button").forEach(b => {
      b.classList.toggle("on", b.dataset.grain === activeGrain);
      b.onclick = () => {
        const g = b.dataset.grain;
        if (g === activeGrain) return;
        setGrain(g);
        gt.querySelectorAll("button").forEach(x => x.classList.toggle("on", x.dataset.grain === g));
        renderCompactNav();
        if (g === "hour") {
          const ks = keysInFam(activeFamHour, "hour");
          if (ks.length) showTab("mod-hour-"+ks[0]);
        } else if (activeFam === "meta") {
          showTab("synthese");
        } else {
          const ks = keysInFam(activeFam, "day");
          if (ks.length) showTab("mod-"+ks[0]);
          else showTab("synthese");
        }
      };
    });
  }
  renderCompactNav();
}
function renderCompactNav(){
  const famEl = document.getElementById("famRow");
  const bar = document.getElementById("tabbar");
  const fams = activeGrain === "hour"
    ? FAMILIES.filter(f => f.id !== "meta")
    : FAMILIES;
  const curFam = currentFamId();
  famEl.innerHTML = fams.map(f =>
    `<button type="button" class="fam ${f.id===curFam?"on":""}" data-fam="${f.id}">${esc(f.label)}</button>`
  ).join("");
  famEl.querySelectorAll(".fam").forEach(b => b.onclick = () => {
    setCurrentFam(b.dataset.fam);
    renderCompactNav();
    const fid = b.dataset.fam;
    if (fid === "meta") showTab("synthese");
    else {
      const ks = keysInFam(fid, activeGrain);
      if (ks.length) showTab((activeGrain==="hour"?"mod-hour-":"mod-")+ks[0]);
      else showTab("synthese");
    }
  });
  if (curFam === "meta") {
    bar.innerHTML = [
      ["synthese","Synthèse"],
      ["configs","Configs"],
      ["help","? Méthode"],
      ["overview","Vue d’ensemble"],
    ].map(([id,k]) =>
      `<button type="button" class="tab meta" data-tab="${id}"><span class="k">${k}</span></button>`
    ).join("");
  } else {
    const prefix = activeGrain === "hour" ? "mod-hour-" : "mod-";
    const pool = activeGrain === "hour" ? rankedHour : rankedDay;
    bar.innerHTML = keysInFam(curFam, activeGrain).map(key => {
      const m = pool.find(x => x.key===key);
      return `<button type="button" class="tab" data-tab="${prefix}${key}" title="${esc(tensorModes(m||key))}">
        <span class="k">${esc(shortLabel(key))}</span></button>`;
    }).join("") || `<span class="tab"><span class="k">Aucun tenseur</span></span>`;
  }
  bar.querySelectorAll(".tab[data-tab]").forEach(b => b.onclick = () => showTab(b.dataset.tab));
}
function renderSubTabs(){ renderCompactNav(); }
function renderSubTabsHour(){ renderCompactNav(); }

function showTab(id){
  const grain = id.startsWith("mod-hour-") ? "hour" : "day";
  if (id.startsWith("mod-")) setGrain(grain);
  if (grain === "hour") activeFamHour = famOf(id);
  else activeFam = famOf(id);
  document.querySelectorAll("#grainToggle button").forEach(b =>
    b.classList.toggle("on", b.dataset.grain === activeGrain)
  );
  document.getElementById("helpBtn")?.classList.toggle("on", id === "help");
  renderCompactNav();
  document.querySelectorAll("#tabbar .tab").forEach(b => {
    const on = b.dataset.tab === id;
    b.classList.toggle("on", on);
    b.setAttribute("aria-selected", on ? "true" : "false");
  });
  document.querySelectorAll(".tab-panel").forEach(p => { p.hidden = p.dataset.tab !== id; });
  if (id === "overview") {
    paintComparatif();
    requestAnimationFrame(() => { try { Plotly.Plots.resize(document.getElementById("chartDims")); } catch(e) {} });
  }
  if (id.startsWith("mod-")) {
    const key = tabKey(id);
    paintMod(grain, key);
    showSub(grain, key, subView[domKey(grain, key)] || "temps");
    requestAnimationFrame(() => resizeModPlots(grain, key));
  }
  try { history.replaceState(null, "", "#" + id); } catch(e) {}
  window.scrollTo(0, 0);
}

function showSub(grain, key, which){
  const dk = domKey(grain, key);
  subView[dk] = which;
  const root = document.getElementById("panel-mod-"+dk);
  if (!root) return;
  root.querySelectorAll(".subtab").forEach(b => b.classList.toggle("on", b.dataset.sub===which));
  root.querySelectorAll(".subpanel").forEach(p => { p.hidden = p.dataset.sub !== which; });
  // Couplé : peindre signatures + réseaux quand on ouvre une Ck (sections toujours visibles)
  if (String(which||"").startsWith("c")) {
    const m = poolOf(grain).find(x => x.key === key);
    const c = m && (m.components||[]).find(x => ("c"+x.id) === which);
    if (m && m.coupled && c) {
      const col = COLORS[((c.id||1)-1) % COLORS.length];
      paintCompDeep(dk, c, col, m, "sig");
      paintCompDeep(dk, c, col, m, "net");
    }
  }
  requestAnimationFrame(() => resizeModPlots(grain, key));
}

function paintComparatif(){
  if (painted.has("overview")) return;
  painted.add("overview");
  const pool = rankedDay;
  const labels = pool.map(m => m.key);
  Plotly.newPlot("chartDims", [
    {
      type:"bar", name:"Comptes (users)",
      x: labels, y: pool.map(m => m.n_users),
      marker:{color:"#0f6e6a"},
      hovertemplate:"%{x}<br>%{y:,} comptes<extra></extra>"
    },
    {
      type:"bar", name:"Objets (mid)",
      x: labels, y: pool.map(m => m.n_mid),
      marker:{color:"#1f4e79"},
      hovertemplate:"%{x}<br>%{y:,} objets mid<extra></extra>"
    }
  ], {
    barmode:"group",
    margin:{t:30,r:20,b:70,l:50}, paper_bgcolor:"#fff", plot_bgcolor:"#fff",
    yaxis:{title:"Effectif", rangemode:"tozero"},
    xaxis:{tickangle:-30},
    legend:{orientation:"h", y:1.15}
  }, {responsive:true, displayModeBar:false});

  document.querySelector("#overviewTable tbody").innerHTML = pool.map((m)=>{
    const actors = (m.aggregate?.top_actors||[]).slice(0,5).map(a=>xLink(a.label)).join(", ") || "—";
    const mids = (m.aggregate?.top_mids||[]).slice(0,5).map(a =>
      entityLink(a.id || a.label)
    ).join(", ") || "—";
    return `<tr data-goto="mod-${m.key}" style="cursor:pointer">
      <td><div class="modes" style="margin:0 0 6px;font-size:12px">${formatModesHtml(tensorModes(m))}</div>
        <span class="cap">${esc(shortLabel(m.key))} · <code>${esc(m.key)}</code></span></td>
      <td>${fmt(m.n_users)}</td>
      <td>${fmt(m.n_mid)}</td>
      <td>${fmt(m.n_days)}</td>
      <td>${actors}</td>
      <td>${mids}</td></tr>`;
  }).join("");
  document.querySelectorAll("#overviewTable tbody tr").forEach(tr => {
    tr.addEventListener("click", (e) => {
      if (e.target.closest("a")) return;
      showTab(tr.dataset.goto);
    });
  });
}

function modSectionHtml(m, grain){
  const dk = domKey(grain, m.key);
  const tab = grain === "hour" ? "mod-hour-" + m.key : "mod-" + m.key;
  const ax = axisMeta(m);
  const grainTag = grain === "hour" ? `<span class="code">horaire</span>` : "";
  const facCTab = ax.hasTime
    ? `${esc(ax.mode2)} (tous rangs)`
    : `${esc(ax.mode2)} — facteur C (tous rangs)`;
  const facCCap = ax.hasTime
    ? `Poids du facteur <b>${esc(ax.mode2)}</b> pour chaque composante (non tronqué).`
    : `Contribution CP du facteur C (<b>${esc(ax.mode2)}</b>) — ce tenseur n’a <b>pas</b> d’axe temps.`;
  const hasMid2 = !!(m.coupled && m.mid2_label);
  const sec1Title = hasMid2
    ? `1 · Facteurs — ${esc(ax.mode0)} × ${esc(ax.mode1)} × ${esc(m.mid2_label)}`
    : `1 · Facteurs A × B — ${esc(ax.mode0)} &amp; ${esc(ax.mode1)}`;
  const sec2Title = ax.hasTime
    ? `2 · Facteur C — ${esc(ax.mode2)}${hasMid2 ? ` <span class="hint">(bras 1 plein · bras 2 pointillé)</span>` : ""}`
    : `2 · Facteur C — ${esc(ax.mode2)} <span class="hint">(pas un axe temps)</span>`;
  const foldActorsLabel = ax.hasUsers ? "Émetteurs &amp; pubs" : esc(ax.mode0);
  const nMid2 = m.n_mid2 != null ? m.n_mid2 : (m.stats && m.stats.n_mid2);
  return `
    <section class="panel section-mod tab-panel" id="panel-mod-${dk}" data-tab="${tab}" data-grain="${grain}" data-key="${esc(m.key)}" role="tabpanel" hidden>
      <div class="mod-banner">
        <div class="modes-formula" title="Schéma du tenseur">${formatModesHtml(tensorModes(m))}</div>
        <div class="row">
          <span class="title">${esc(shortLabel(m.key))}</span>
          <span class="code">${esc(m.key)}</span>
          ${grainTag}
          <span class="hint">${esc(m.blurb||m.label||"")}</span>
        </div>
      </div>
      <div class="kpi">
        <div class="box"><div class="v">${fmt(m.n_users)}</div><div class="l">${esc(ax.mode0)}</div></div>
        <div class="box"><div class="v">${fmt(m.n_mid)}</div><div class="l">${esc(ax.mode1)}</div></div>
        ${hasMid2 ? `<div class="box"><div class="v">${fmt(nMid2||"—")}</div><div class="l">${esc(m.mid2_label)}</div></div>` : ""}
        <div class="box"><div class="v">${fmt(m.n_days)}</div><div class="l">${esc(ax.mode2)}</div></div>
        <div class="box"><div class="v">R=${m.rank}</div><div class="l">Rang CP</div></div>
      </div>
      <div class="subtabs" id="subtabs-${dk}">
        <button type="button" class="subtab on" data-sub="temps">${facCTab}</button>
        ${(m.components||[]).map(c => {
          const pct = compSignalPct(c);
          const pctLab = pct!=null ? `<span class="pct">${pct}%</span>` : "";
          const weak = c.weak_signal || (pct!=null && pct < 1);
          const cls = weak ? "subtab comp-tab weak" : "subtab comp-tab";
          const tip = weak ? "Rang faible (&lt;1% du signal Kruskal)" : "% du signal Kruskal (λ)";
          return `<button type="button" class="${cls}" data-sub="c${c.id}" style="--c:${COLORS[(c.id-1)%COLORS.length]}" title="${tip}">C${c.id}${pctLab}</button>`;
        }).join("")}
        <button type="button" class="subtab" data-sub="diag">Homogénéité / diag</button>
      </div>
      <div class="subpanel" data-sub="temps">
        <div id="time-${dk}" class="plot"></div>
        <p class="cap">${facCCap}</p>
        <div class="comp-analyse-list" id="phrases-${dk}"></div>
      </div>
      ${(m.components||[]).map(c => `
      <div class="subpanel" data-sub="c${c.id}" hidden>
        <div class="comp-brief" id="cbrief-${dk}-c${c.id}"></div>
        <nav class="comp-nav" aria-label="Sections C${c.id}">
          <a href="#cwho-${dk}-c${c.id}">1 · A × B${m.coupled?" × B₂":""}</a>
          <a href="#ctime-sec-${dk}-c${c.id}">2 · Facteur C</a>
          <a href="#cbeh-sec-${dk}-c${c.id}">3 · Suite</a>
          <a href="#csig-fold-${dk}-c${c.id}">${m.coupled?"4 · Signatures":"Signature"}</a>
          <a href="#cnet-fold-${dk}-c${c.id}">${m.coupled?"5 · Réseaux":"Réseau"}</a>
          <a href="#cact-fold-${dk}-c${c.id}">${foldActorsLabel}</a>
        </nav>
        <section class="comp-sec" id="cwho-${dk}-c${c.id}">
          <h4 class="sec-title"><span class="n">1</span> ${sec1Title}</h4>
          <p class="cap">Contribution CP de chaque variable (même ordre de grandeur que w₁).</p>
          <div class="comp-graphs who-first">
            <div>
              <h4>${esc(ax.mode0)} <span class="hint">facteur A</span></h4>
              <div id="cusers-${dk}-c${c.id}" class="plot tall"></div>
            </div>
            <div>
              <h4>${esc(ax.mode1)} <span class="hint">facteur B</span></h4>
              <div id="cmid-${dk}-c${c.id}" class="plot tall"></div>
            </div>
            <div id="cmid2wrap-${dk}-c${c.id}" hidden>
              <h4>${esc(m.mid2_label||"MID₂")} <span class="hint">bras 2 (tenseur 2)</span></h4>
              <div id="cmid2-${dk}-c${c.id}" class="plot tall"></div>
            </div>
          </div>
        </section>
        <section class="comp-sec" id="ctime-sec-${dk}-c${c.id}">
          <h4 class="sec-title"><span class="n">2</span> ${sec2Title}</h4>
          <div id="ctime-${dk}-c${c.id}" class="plot"></div>
        </section>
        <section class="comp-sec" id="cbeh-sec-${dk}-c${c.id}">
          <h4 class="sec-title"><span class="n">3</span> ${ax.hasUsers ? "Comportements agrégés" : "Comportements"}</h4>
          <p class="cap">${ax.hasUsers
            ? "Tops cibles RT / mentions / hashtags / URLs des émetteurs filtrés."
            : `Non applicable — tenseur sans mode émetteur (facteur A = ${esc(ax.mode0)}).`}</p>
          <div id="cbeh-${dk}-c${c.id}"></div>
        </section>
        ${m.coupled ? `
        <section class="comp-sec" id="csig-fold-${dk}-c${c.id}" data-deep="sig">
          <h4 class="sec-title"><span class="n">4</span> Signatures spatio-temporelles (bras 1 ∥ bras 2)</h4>
          <p class="cap">w<sub>A</sub>×w<sub>C</sub> et w<sub>MID</sub>×w<sub>C</sub> pour chaque bras · pic en pointillés</p>
          <div class="sig-pair dual">
            <div class="sig-pane">
              <h5>Bras 1 · ${esc(ax.mode1)}</h5>
              <div id="csig-${dk}-c${c.id}" class="plot sig-plot"></div>
            </div>
            <div class="sig-pane">
              <h5>Bras 2 · ${esc(m.mid2_label||"MID₂")}</h5>
              <div id="csig2-${dk}-c${c.id}" class="plot sig-plot"></div>
            </div>
          </div>
        </section>
        <section class="comp-sec" id="cnet-fold-${dk}-c${c.id}" data-deep="net">
          <h4 class="sec-title"><span class="n">5</span> Réseaux (bras 1 ∥ bras 2)</h4>
          <p class="cap">Un graphe par variable MID · liens = objets partagés · AF 2D + spring</p>
          <div class="net-pair dual" id="cnetpair-${dk}-c${c.id}">
            <div class="net-pane">
              <h5 id="cnettitle-${dk}-c${c.id}">Bras 1</h5>
              <div class="net-legend" id="cnetleg-${dk}-c${c.id}"></div>
              <div id="cnet-${dk}-c${c.id}" class="plot net-plot"></div>
            </div>
            <div class="net-pane" id="cnet2wrap-${dk}-c${c.id}">
              <h5 id="cnet2title-${dk}-c${c.id}">Bras 2</h5>
              <div class="net-legend" id="cnet2leg-${dk}-c${c.id}"></div>
              <div id="cnet2-${dk}-c${c.id}" class="plot net-plot"></div>
            </div>
          </div>
        </section>` : `
        <details class="comp-fold" id="csig-fold-${dk}-c${c.id}" data-deep="sig">
          <summary>Signature A×C / B×C <span class="hint">ouvrir si besoin</span></summary>
          <div class="fold-body">
            <p class="sig-sub">w<sub>A</sub>×w<sub>C</sub> et w<sub>B</sub>×w<sub>C</sub> (${esc(ax.mode0)} × ${esc(ax.mode2)} · ${esc(ax.mode1)} × ${esc(ax.mode2)})</p>
            <div id="csig-${dk}-c${c.id}" class="plot sig-plot"></div>
          </div>
        </details>
        <details class="comp-fold" id="cnet-fold-${dk}-c${c.id}" data-deep="net">
          <summary>Réseau (co-occurrences facteur B) <span class="hint">ouvrir si besoin</span></summary>
          <div class="fold-body">
            <p class="cap">Liens = objets du facteur B partagés · AF 2D + spring</p>
            <div class="net-pair" id="cnetpair-${dk}-c${c.id}">
              <div class="net-pane">
                <h5 id="cnettitle-${dk}-c${c.id}">Réseau</h5>
                <div class="net-legend" id="cnetleg-${dk}-c${c.id}"></div>
                <div id="cnet-${dk}-c${c.id}" class="plot net-plot"></div>
              </div>
            </div>
          </div>
        </details>`}
        <details class="comp-fold" id="cact-fold-${dk}-c${c.id}" data-deep="actors">
          <summary>${ax.hasUsers ? "Émetteurs &amp; publications" : esc(ax.mode0)+" retenus"} <span class="hint">ouvrir si besoin</span></summary>
          <div class="fold-body">
            <p class="cap">${ax.hasUsers
              ? "Émetteurs retenus (même ordre de grandeur que w₁) · exclus en <em>grisé</em> (hors analyses pubs / comportements / réseau)"
              : "Entités du facteur A (pas d’émetteurs dans ce tenseur) · même ordre de grandeur que w₁"}</p>
            <div class="actor-metrics-wrap" id="cactors-${dk}-c${c.id}"></div>
            ${ax.hasUsers ? `<h4 style="margin:16px 0 6px;font-size:13px">Publications liées</h4>
            <p class="cap">Uniquement les émetteurs retenus · filtre RT · objets MID matchés</p>
            <div class="pubs-panel" id="cpubs-${dk}-c${c.id}"></div>`
              : `<div class="pubs-panel" id="cpubs-${dk}-c${c.id}" hidden></div>`}
          </div>
        </details>
      </div>`).join("")}
      <div class="subpanel" data-sub="diag" hidden>
        <div class="grid2">
          <div>
            <h4>PCA des composantes (profils users)</h4>
            <div id="cpca-${dk}" class="plot"></div>
            <p class="cap">Chaque point = une composante, projetée depuis ses poids user (heatmap). Proches = régimes homogènes.</p>
          </div>
          <div>
            <h4>Similarité cosinus C×C (users)</h4>
            <div id="csim-${dk}" class="plot"></div>
          </div>
        </div>
        <div class="grid2">
          <div>
            <h4>PCA users (facteurs CP)</h4>
            <div id="pca-${dk}" class="plot tall"></div>
          </div>
          <div>
            <h4>Heatmap user × rang</h4>
            <div id="heat-${dk}" class="plot tall"></div>
          </div>
        </div>
        <div id="gini-${dk}" class="plot sm"></div>
      </div>
    </section>`;
}

function buildModSections(){
  const root = document.getElementById("modalites");
  root.innerHTML =
    rankedDay.map(m => modSectionHtml(m, "day")).join("") +
    (HAS_HOUR ? rankedHour.map(m => modSectionHtml(m, "hour")).join("") : "");
  root.querySelectorAll(".subtab").forEach(btn => {
    btn.onclick = () => {
      const sec = btn.closest(".section-mod");
      showSub(sec.dataset.grain || "day", sec.dataset.key, btn.dataset.sub);
    };
  });
}

function resizeModPlots(grain, key){
  const dk = domKey(grain, key);
  const m = poolOf(grain).find(x => x.key === key);
  const ids = ["time","gini","pca","heat","cpca","csim"].map(p => p + "-" + dk);
  (m?.components||[]).forEach(c => {
    ids.push(
      `ctime-${dk}-c${c.id}`, `cusers-${dk}-c${c.id}`, `cmid-${dk}-c${c.id}`, `cmid2-${dk}-c${c.id}`,
      `csig-${dk}-c${c.id}`, `csig2-${dk}-c${c.id}`, `cnet-${dk}-c${c.id}`, `cnet2-${dk}-c${c.id}`
    );
  });
  ids.forEach(id => {
    const el = document.getElementById(id);
    if (el && el.offsetParent !== null) try { Plotly.Plots.resize(el); } catch(e) {}
  });
}

function fmtTop(rows, {hash=false, n=5, web=false}={}){
  const slice = (rows||[]).slice(0, n);
  if (!slice.length) return "—";
  return `<ul class="toplist">${slice.map(x => {
    let lab;
    if (hash) lab = "#"+esc(x.label);
    else if (web || looksLikeWeb(x.id || x.label)) lab = webLink(x.id || x.label);
    else lab = entityLink(x.label);
    return `<li>${lab} <span class="cap">(${x.n})</span></li>`;
  }).join("")}</ul>`;
}

function forceLayout(nodes, edges, W, H, iters){
  const n = nodes.length;
  if (!n) return {};
  const pos = {};
  const R = Math.min(W, H) * 0.38;
  nodes.forEach((nd, i) => {
    const a = (2 * Math.PI * i) / n - Math.PI / 2;
    pos[nd.id] = { x: W/2 + R * Math.cos(a), y: H/2 + R * Math.sin(a) };
  });
  const k = Math.sqrt((W * H) / Math.max(n, 1));
  const nIter = iters || 90;
  for (let it = 0; it < nIter; it++) {
    const disp = {};
    nodes.forEach(nd => { disp[nd.id] = { x:0, y:0 }; });
    for (let i = 0; i < n; i++) {
      for (let j = i + 1; j < n; j++) {
        const a = nodes[i], b = nodes[j];
        let dx = pos[a.id].x - pos[b.id].x;
        let dy = pos[a.id].y - pos[b.id].y;
        let dist = Math.sqrt(dx*dx + dy*dy) || 0.01;
        const f = (k * k) / dist;
        dx = dx / dist * f; dy = dy / dist * f;
        disp[a.id].x += dx; disp[a.id].y += dy;
        disp[b.id].x -= dx; disp[b.id].y -= dy;
      }
    }
    (edges || []).forEach(e => {
      if (!pos[e.source] || !pos[e.target]) return;
      let dx = pos[e.target].x - pos[e.source].x;
      let dy = pos[e.target].y - pos[e.source].y;
      let dist = Math.sqrt(dx*dx + dy*dy) || 0.01;
      const ew = (e.n_shared != null ? e.n_shared : e.weight) || 1;
      const f = (dist * dist) / k * 0.08 * Math.min(3, Math.sqrt(ew));
      dx = dx / dist * f; dy = dy / dist * f;
      disp[e.source].x += dx; disp[e.source].y += dy;
      disp[e.target].x -= dx; disp[e.target].y -= dy;
    });
    const cool = 0.85 * (1 - it / nIter);
    nodes.forEach(nd => {
      let dx = disp[nd.id].x, dy = disp[nd.id].y;
      const d = Math.sqrt(dx*dx + dy*dy) || 1;
      pos[nd.id].x += (dx / d) * Math.min(d, 8 * cool);
      pos[nd.id].y += (dy / d) * Math.min(d, 8 * cool);
      pos[nd.id].x = Math.max(28, Math.min(W - 28, pos[nd.id].x));
      pos[nd.id].y = Math.max(28, Math.min(H - 28, pos[nd.id].y));
    });
  }
  return pos;
}

function nodeSizeByDegree(deg, maxDeg){
  const d = Number(deg)||0, m = Math.max(maxDeg||1, 1);
  return 8 + 28 * Math.sqrt(d / m);
}
function noverlapPixels(nodes, pos, sizeFn, iters){
  const ids = nodes.map(n => n.id);
  const r = {};
  ids.forEach(id => { r[id] = 0.55 * sizeFn(id) + 10; }); // rayon + marge label
  for (let it=0; it<(iters||90); it++){
    let moved=false;
    for (let i=0;i<ids.length;i++){
      for (let j=i+1;j<ids.length;j++){
        const a=ids[i], b=ids[j];
        let dx=pos[a].x-pos[b].x, dy=pos[a].y-pos[b].y;
        let dist=Math.hypot(dx,dy);
        const minD=r[a]+r[b];
        if (dist >= minD) continue;
        if (dist < 1e-6){ const ang=((i*17+j*31)%360)*Math.PI/180; dx=Math.cos(ang); dy=Math.sin(ang); dist=1e-6; }
        const push=0.5*(minD-dist), ux=dx/dist, uy=dy/dist;
        pos[a].x+=ux*push; pos[a].y+=uy*push; pos[b].x-=ux*push; pos[b].y-=uy*push;
        moved=true;
      }
    }
    if (!moved) break;
  }
  return pos;
}
function netPalette(theme){
  // deux thèmes distincts pour bras 1 / bras 2 (nœuds = poids CP, liens = n_shared)
  if (theme === "arm2") {
    return {
      node: [[0,"#d7e0ea"],[0.4,"#3d5a80"],[0.72,"#7b4b94"],[1,"#9b2226"]],
      edge: [[0,"#c5d4e0"],[0.35,"#4a6fa5"],[0.65,"#8e5ea8"],[1,"#ae3b4a"]],
      tip:"#1c2a3a", tipBorder:"#3d5a80", paper:"#f6f8fb", ink:"#1c2a3a", strong:"#7b4b94"
    };
  }
  return {
    node: [[0,"#d5e8e4"],[0.4,"#1a7a72"],[0.72,"#c47a1a"],[1,"#9a3412"]],
    edge: [[0,"#c9ddd8"],[0.35,"#2a8f86"],[0.65,"#d0892a"],[1,"#b45309"]],
    tip:"#14323f", tipBorder:"#1a7a72", paper:"#f7faf9", ink:"#14323f", strong:"#c47a1a"
  };
}
function paintNetwork(elId, network, color, theme){
  const el = document.getElementById(elId);
  if (!el) return;
  const net = network || {nodes:[], edges:[]};
  const nodes = net.nodes || [];
  const edges = net.edges || [];
  if (!nodes.length) {
    el.innerHTML = "<p class='cap' style='padding:16px'>Aucun acteur.</p>";
    return;
  }
  const pal = netPalette(theme || "arm1");
  const W = Math.max(560, el.clientWidth || 720), H = 520;
  const maxDeg = Math.max(...nodes.map(n => Number(n.degree)||0), 1);
  let pos = {};
  const hasPca = nodes.some(n => n.x != null) || String(net.layout||"").startsWith("pca");
  if (hasPca) {
    const xs = nodes.map(n => Number(n.x)||0), ys = nodes.map(n => Number(n.y)||0);
    const minX=Math.min(...xs), maxX=Math.max(...xs), minY=Math.min(...ys), maxY=Math.max(...ys);
    const sx = (maxX-minX)||1, sy = (maxY-minY)||1;
    const pad = 78;
    // projection AF + léger stretch pour aérer
    nodes.forEach(n => {
      const nx = ((Number(n.x)||0)-minX)/sx;
      const ny = ((Number(n.y)||0)-minY)/sy;
      pos[n.id] = {
        x: pad + Math.pow(nx, 0.92) * (W-2*pad),
        y: pad + Math.pow(ny, 0.92) * (H-2*pad)
      };
    });
  } else {
    pos = forceLayout(nodes, edges, W, H, 140);
  }
  // anti-chevauchement pixel (rayon ∝ taille degré)
  const sizeOf = (id) => {
    const n = nodes.find(x => x.id === id);
    return nodeSizeByDegree(n && n.degree, maxDeg);
  };
  pos = noverlapPixels(nodes, pos, sizeOf, 120);
  // clip soft dans le cadre
  nodes.forEach(n => {
    pos[n.id].x = Math.max(44, Math.min(W-44, pos[n.id].x));
    pos[n.id].y = Math.max(44, Math.min(H-44, pos[n.id].y));
  });

  const modeLab = net.mode_label || (net.mode === "rt" ? "RT entre acteurs" : "Co-objets MID");
  const edgeFr = net.edge_fr || "objets partagés";
  // Taille lien = nombre d’éléments MID partagés (n_shared)
  function nShared(e){
    if (e.n_shared != null) return Number(e.n_shared)||0;
    return (e.shared || e.shared_targets || []).length;
  }
  const shareCounts = edges.map(nShared);
  const maxShare = Math.max(...shareCounts, 1);
  const maxWcp = Math.max(...nodes.map(n => Number(n.w)||0), 1e-9);
  const CP_SCALE = pal.node;
  const EDGE_SCALE = pal.edge;
  function lerpScale(scale, t){
    const x = Math.max(0, Math.min(1, t));
    let a=scale[0], b=scale[scale.length-1];
    for (let i=0;i<scale.length-1;i++){
      if (x >= scale[i][0] && x <= scale[i+1][0]){ a=scale[i]; b=scale[i+1]; break; }
    }
    const u = (x - a[0]) / ((b[0]-a[0])||1);
    const pa=a[1], pb=b[1];
    const ra=parseInt(pa.slice(1,3),16), ga=parseInt(pa.slice(3,5),16), ba=parseInt(pa.slice(5,7),16);
    const rb=parseInt(pb.slice(1,3),16), gb=parseInt(pb.slice(3,5),16), bb=parseInt(pb.slice(5,7),16);
    const r=Math.round(ra+(rb-ra)*u), g=Math.round(ga+(gb-ga)*u), bl=Math.round(ba+(bb-ba)*u);
    return `rgb(${r},${g},${bl})`;
  }
  function lerpColor(t){ return lerpScale(EDGE_SCALE, t); }
  function edgeWidth(ns){
    const rel = Math.sqrt((Number(ns)||0) / maxShare);
    return 0.9 + 5.5 * rel; // mince → épais selon n_shared
  }
  function edgeHoverHtml(e){
    const shared = e.shared || e.shared_targets || [];
    const ns = nShared(e);
    const head = `<b>${esc(e.source_label||"")} — ${esc(e.target_label||"")}</b>`;
    if (e.kind === "rt") return `${head}<br>${esc(modeLab)} · poids <b>${e.weight}</b>`;
    const lines = [
      head,
      `${esc(modeLab)} · <b>${ns}</b> ${esc(edgeFr)}` +
        ` <span style="opacity:.75">(couleur/épaisseur = n distincts)</span>`,
      `<span style="opacity:.8">Objets MID Ck partagés :</span>`
    ];
    if (!shared.length) lines.push("· (aucun détail)");
    else shared.forEach(t => lines.push("· " + esc(t)));
    if (ns > shared.length) lines.push(`· … +${ns - shared.length} autres`);
    return lines.join("<br>");
  }
  // Arêtes par strates de n_shared → épaisseur + couleur (hover via tooltip custom, pas de pastilles)
  const edgeTraces = [];
  const edgeMeta = []; // pour hit-test souris
  const strata = [
    {lo:0, hi:0.25, name:"Peu d’éléments partagés"},
    {lo:0.25, hi:0.5, name:"Partage moyen"},
    {lo:0.5, hi:0.75, name:"Beaucoup d’éléments"},
    {lo:0.75, hi:1.01, name:"Partage dominant"}
  ];
  strata.forEach((st, si) => {
    const xs=[], ys=[];
    let widthSum=0, nIn=0;
    edges.forEach((e, ei) => {
      const ns = shareCounts[ei];
      const rel = ns / maxShare;
      if (rel < st.lo || rel >= st.hi) return;
      const a = pos[e.source], b = pos[e.target];
      if (!a || !b) return;
      xs.push(a.x, b.x, null); ys.push(a.y, b.y, null);
      widthSum += edgeWidth(ns); nIn++;
      edgeMeta.push({ a, b, html: edgeHoverHtml(e), ns });
    });
    if (!xs.length) return;
    const midT = (st.lo + Math.min(st.hi, 1)) / 2;
    const wAvg = widthSum / Math.max(nIn, 1);
    edgeTraces.push({
      type:"scatter", mode:"lines", name: st.name,
      x:xs, y:ys, hoverinfo:"skip",
      line:{ color: lerpColor(midT), width: wAvg },
      opacity: 0.4 + 0.15 * si
    });
  });
  function bindEdgeHover(gd){
    if (!gd || !edgeMeta.length) return;
    let tip = gd.querySelector(".net-edge-tip");
    if (!tip) {
      tip = document.createElement("div");
      tip.className = "net-edge-tip";
      tip.setAttribute("role", "tooltip");
      Object.assign(tip.style, {
        position:"absolute", display:"none", zIndex:"40", pointerEvents:"none",
        maxWidth:"360px", padding:"8px 11px", borderRadius:"8px",
        background:pal.tip, color:"#f4faf9", fontSize:"12px", lineHeight:"1.4",
        boxShadow:"0 8px 22px rgba(20,40,50,.22)", border:"1px solid "+pal.tipBorder
      });
      gd.style.position = "relative";
      gd.appendChild(tip);
    }
    const toPix = (x, y) => {
      try {
        const xa = gd._fullLayout.xaxis, ya = gd._fullLayout.yaxis;
        return { x: xa._offset + xa.l2p(x), y: ya._offset + ya.l2p(y) };
      } catch (err) {
        return { x, y };
      }
    };
    const distSeg = (px, py, ax, ay, bx, by) => {
      const dx=bx-ax, dy=by-ay, L=dx*dx+dy*dy||1;
      let t=((px-ax)*dx+(py-ay)*dy)/L; t=Math.max(0, Math.min(1, t));
      return Math.hypot(px-(ax+t*dx), py-(ay+t*dy));
    };
    const onMove = (ev) => {
      const rect = gd.getBoundingClientRect();
      const px = ev.clientX - rect.left, py = ev.clientY - rect.top;
      // priorité aux nœuds : pas de tip lien dessus
      for (const n of nodes) {
        const P = toPix(pos[n.id].x, pos[n.id].y);
        const r = 0.55 * nodeSizeByDegree(n.degree, maxDeg) + 6;
        if (Math.hypot(px - P.x, py - P.y) <= r) {
          tip.style.display = "none";
          return;
        }
      }
      let best = null, bestD = Infinity;
      edgeMeta.forEach(ed => {
        const A = toPix(ed.a.x, ed.a.y), B = toPix(ed.b.x, ed.b.y);
        const d = distSeg(px, py, A.x, A.y, B.x, B.y);
        const tol = 12 + 0.7 * edgeWidth(ed.ns);
        if (d <= tol && d < bestD) { bestD = d; best = ed; }
      });
      if (!best) { tip.style.display = "none"; return; }
      tip.innerHTML = best.html;
      tip.style.display = "block";
      const tw = tip.offsetWidth || 200, th = tip.offsetHeight || 60;
      let left = px + 14, top = py - th - 10;
      if (left + tw > rect.width - 8) left = px - tw - 10;
      if (top < 4) top = py + 14;
      tip.style.left = Math.max(4, left) + "px";
      tip.style.top = Math.max(4, top) + "px";
    };
    const hide = () => { tip.style.display = "none"; };
    gd.removeEventListener("mousemove", gd._netEdgeMove);
    gd.removeEventListener("mouseleave", gd._netEdgeLeave);
    gd._netEdgeMove = onMove;
    gd._netEdgeLeave = hide;
    gd.addEventListener("mousemove", onMove);
    gd.addEventListener("mouseleave", hide);
  }
  const degThresh = Math.max(2, Math.ceil(0.35 * maxDeg));
  const wThresh = 0.55 * maxWcp; // highlight labels des poids CP forts
  function nodeTrace(subset, name, fade){
    return {
      type:"scatter", mode:"markers+text", name,
      x:subset.map(n => pos[n.id].x), y:subset.map(n => pos[n.id].y),
      text:subset.map(n =>
        ((Number(n.degree)||0) >= degThresh || (Number(n.w)||0) >= wThresh) ? n.label : ""
      ),
      textposition:"top center",
      textfont:{ size:10, color:pal.ink, family:"Georgia, serif" },
      cliponaxis:false,
      customdata:subset.map(n => ({
        id:n.id, label:n.label, w:n.w, n_tweets:n.n_tweets,
        share_rt:n.share_rt, degree:n.degree, n_orig:n.n_orig
      })),
      marker:{
        size:subset.map(n => nodeSizeByDegree(n.degree, maxDeg)),
        color:subset.map(n => Number(n.w)||0),
        colorscale: CP_SCALE,
        cmin:0, cmax:maxWcp,
        opacity: fade,
        line:{
          width: subset.map(n => (Number(n.w)||0) >= wThresh ? 2.2 : 1.0),
          color: subset.map(n => (Number(n.w)||0) >= wThresh ? pal.strong : "#ffffff")
        },
        colorbar: name === "Acteurs (poids CP)" ? {
          title:{ text:"poids CP", font:{size:11} },
          thickness:11, len:0.42, y:0.32, tickfont:{size:10}
        } : undefined,
        showscale: name === "Acteurs (poids CP)"
      },
      hovertemplate:
        "<b>%{customdata.label}</b><br>poids CP <b>%{customdata.w:.3f}</b><br>" +
        "degré <b>%{customdata.degree}</b><br>" +
        "pubs %{customdata.n_tweets} · %RT %{customdata.share_rt:.0%}<extra></extra>"
    };
  }
  const linked = nodes.filter(n => !n.isolated);
  const isol = nodes.filter(n => n.isolated);
  const traces = edgeTraces.concat([
    nodeTrace(linked, "Acteurs (poids CP)", 0.94),
    ...(isol.length ? [nodeTrace(isol, "Sans lien", 0.38)] : [])
  ]);
  Plotly.newPlot(elId, traces, {
    margin:{t:40,r:68,b:18,l:18},
    paper_bgcolor:pal.paper, plot_bgcolor:pal.paper,
    title:{ text: modeLab + " · liens ∝ objets partagés · nœuds = poids CP", font:{size:11, color:"#5a6570"} },
    xaxis:{visible:false, zeroline:false, showgrid:false, scaleanchor:"y", scaleratio:1, range:[-8, W+8]},
    yaxis:{visible:false, zeroline:false, showgrid:false, range:[-8, H+8]},
    legend:{orientation:"h", y:1.14, font:{size:10}},
    hovermode:"closest",
    dragmode:"pan"
  }, {
    responsive:true,
    displayModeBar:true,
    displaylogo:false,
    modeBarButtonsToInclude:["pan2d","zoom2d","autoScale2d","resetScale2d"],
    scrollZoom:true
  }).then(() => {
    el.style.cursor = "grab";
    bindEdgeHover(el);
    el.on("plotly_click", (ev) => {
      const pt = ev?.points?.[0];
      const cd = pt?.customdata;
      const cand = (cd && (cd.label || cd)) || pt?.text || "";
      openX(cand);
    });
  });
  let chips = el.parentElement && el.parentElement.querySelector(".x-chips-net");
  if (!chips && el.parentElement) {
    chips = document.createElement("div");
    chips.className = "x-chips x-chips-net";
    el.insertAdjacentElement("afterend", chips);
  }
  if (chips) {
    const byDeg = nodes.slice().sort((a,b)=>(b.degree||0)-(a.degree||0));
    chips.innerHTML = byDeg.slice(0, 24).map(n => xLink(n.label)).join("");
  }
}

function fmtTopList(rows, opts={}){
  const slice = (rows||[]).slice(0, opts.n || 10);
  if (!slice.length) return "<li class='cap'>—</li>";
  return slice.map(x => {
    let lab;
    if (opts.hash) lab = "#"+esc(x.label);
    else if (opts.web || looksLikeWeb(x.id||x.label)) lab = webLink(x.id||x.label);
    else lab = entityLink(x.label);
    return `<li>${lab} <span class="cap">(${x.n})</span></li>`;
  }).join("");
}

function behaviorTopsPanel(bt){
  if (!bt) return "<p class='cap'>Pas de tops comportementaux.</p>";
  const thr = bt.magnitude_threshold != null ? Number(bt.magnitude_threshold).toPrecision(3) : "—";
  const w1 = bt.w_top != null ? Number(bt.w_top).toFixed(3) : "—";
  return `<div class="behavior-tops">
    <p class="meta"><b>${bt.n_actors||0}</b> acteur(s) · w₁=${w1} · seuil ordre de grandeur w≥${thr}</p>
    <div class="col"><h5>Top cibles RT</h5><ul>${fmtTopList(bt.top_rt_targets)}</ul></div>
    <div class="col"><h5>Top mentions</h5><ul>${fmtTopList(bt.top_mentions)}</ul></div>
    <div class="col"><h5>Top hashtags</h5><ul>${fmtTopList(bt.top_hashtags, {hash:true})}</ul></div>
    <div class="col"><h5>Top URLs</h5><ul>${fmtTopList(bt.top_urls, {web:true})}</ul></div>
  </div>`;
}

const FR_MONTHS = ["jan","fév","mars","avr","mai","juin","juil","août","sept","oct","nov","déc"];
function frTimeLabel(s){
  const str = String(s||"");
  const m = str.match(/^(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2}))?/);
  if (!m) return str.length > 18 ? str.slice(0,16) : str;
  const day = `${parseInt(m[3],10)} ${FR_MONTHS[parseInt(m[2],10)-1]}`;
  return m[4] ? `${day} ${m[4]}:${m[5]}` : day;
}

function paintSpatioSignature(elId, c, midLabel, color, ax){
  const el = document.getElementById(elId);
  if (!el) return;
  ax = ax || { mode0:"Facteur A", mode1: midLabel||"Facteur B", mode2:"Facteur C", hasTime:true };
  let times = (c.time || []).slice();
  if (!times.length) {
    el.innerHTML = `<p class='cap' style='padding:16px'>Pas de contributions pour le facteur C (${esc(ax.mode2)}).</p>`;
    return;
  }
  // trop de bins → top poids, puis re-tri
  if (times.length > 90) {
    times = times.slice().sort((a,b)=>(b.w||0)-(a.w||0)).slice(0,90)
      .sort((a,b)=>String(a.day).localeCompare(String(b.day)));
  }
  const actors = (c.users || []).slice().sort((a,b)=>(b.w||0)-(a.w||0)).slice(0,14);
  const mids = (c.mid || []).slice().sort((a,b)=>(b.w||0)-(a.w||0)).slice(0,10);
  if (!actors.length || !mids.length) {
    el.innerHTML = `<p class='cap' style='padding:16px'>${esc(ax.mode0)} ou ${esc(ax.mode1)} insuffisants pour la signature.</p>`;
    return;
  }
  const xRaw = times.map(d => d.day);
  const xLab = ax.hasTime ? xRaw.map(frTimeLabel) : xRaw.map(s => {
    const t = String(s||"");
    return t.length > 28 ? t.slice(0,26)+"…" : t;
  });
  const tw = times.map(d => Number(d.w)||0);
  const twMax = Math.max(...tw, 1e-12);
  const twN = tw.map(v => v / twMax);
  const zA = actors.map(u => tw.map(t => (Number(u.w)||0) * (Number(t)||0)));
  const zM = mids.map(o => tw.map(t => (Number(o.w)||0) * (Number(t)||0)));
  const maxA = Math.max(...zA.flat(), 1e-12);
  const maxM = Math.max(...zM.flat(), 1e-12);
  const zAn = zA.map(row => row.map(v => v / maxA));
  const zMn = zM.map(row => row.map(v => v / maxM));
  const peakIdx = tw.reduce((best,v,i)=> v > tw[best] ? i : best, 0);
  const actorLabs = actors.map(u => u.label || u.id);
  const midLabs = mids.map(o => {
    const lab = o.label || o.id || "";
    return String(lab).length > 28 ? String(lab).slice(0,26)+"…" : lab;
  });
  const midTitle = String(ax.mode1 || midLabel || "Objets").toUpperCase();
  const greenScale = [
    [0, "#f3f5f2"], [0.25, "#c5d4c0"], [0.5, "#7fa37a"],
    [0.75, "#3f6b45"], [1, "#1a3d28"]
  ];
  const peakShape = {
    type:"rect", xref:"x", yref:"paper",
    x0: peakIdx - 0.45, x1: peakIdx + 0.45,
    y0: 0, y1: 1,
    line:{color:"#5a6570", width:1, dash:"dot"},
    fillcolor:"rgba(90,101,112,0.07)"
  };
  const traces = [
    {
      type:"bar", x:xLab, y:twN, name:ax.mode2,
      marker:{color: color || "#2f6b4f", line:{width:0}},
      hovertemplate:"%{x}<br>intensité %{y:.2f}<extra>"+esc(ax.mode2)+"</extra>",
      xaxis:"x", yaxis:"y"
    },
    {
      type:"heatmap", x:xLab, y:actorLabs, z:zAn,
      colorscale: greenScale, zmin:0, zmax:1, showscale:false,
      hovertemplate:"%{y}<br>%{x}<br>%{z:.2f}<extra>"+esc(ax.mode0)+"</extra>",
      xaxis:"x", yaxis:"y2"
    },
    {
      type:"heatmap", x:xLab, y:midLabs, z:zMn,
      colorscale: greenScale, zmin:0, zmax:1,
      colorbar:{title:{text:"Faible → Fort", side:"right"}, len:0.28, y:0.14, thickness:12,
        tickvals:[0,1], ticktext:["Faible","Fort"]},
      hovertemplate:"%{y}<br>%{x}<br>%{z:.2f}<extra>"+esc(ax.mode1)+"</extra>",
      xaxis:"x", yaxis:"y3"
    }
  ];
  const nA = actorLabs.length, nM = midLabs.length;
  const peakLab = xLab[peakIdx];
  const layout = {
    margin:{t:28, r:70, b:48, l:110},
    paper_bgcolor:"#fbfcfd", plot_bgcolor:"#fbfcfd",
    showlegend:false,
    shapes:[peakShape],
    annotations:[
      {text:String(ax.mode2||"C").toUpperCase(), xref:"paper", yref:"paper", x:0.01, y:0.98, showarrow:false,
        font:{size:10, color:"#5a6570"}, xanchor:"left"},
      {text:String(ax.mode0||"A").toUpperCase(), xref:"paper", yref:"paper", x:0.01, y:0.68, showarrow:false,
        font:{size:10, color:"#5a6570"}, xanchor:"left"},
      {text:esc(midTitle), xref:"paper", yref:"paper", x:0.01, y:0.30, showarrow:false,
        font:{size:10, color:"#5a6570"}, xanchor:"left"},
      {text:"pic "+peakLab, xref:"x", yref:"paper", x:peakIdx, y:1.02, showarrow:false,
        font:{size:10, color:"#5a6570"}}
    ],
    xaxis:{
      anchor:"y3", tickangle:-35, tickfont:{size:10},
      showgrid:false, zeroline:false, type:"category"
    },
    yaxis:{
      domain:[0.74, 1.0], title:{text:"", font:{size:10}},
      range:[0, 1.05], showticklabels:false, showgrid:false, zeroline:false
    },
    yaxis2:{
      domain:[0.38, 0.70], autorange:"reversed",
      tickfont:{size:10}, showgrid:false, zeroline:false
    },
    yaxis3:{
      domain:[0.0, 0.32], autorange:"reversed",
      tickfont:{size:10}, showgrid:false, zeroline:false
    }
  };
  // hauteur dynamique selon nb lignes
  el.style.height = Math.max(520, 160 + nA*18 + nM*18) + "px";
  Plotly.newPlot(elId, traces, layout, {responsive:true, displayModeBar:false});
}

const TWITTER_EPOCH_MS = 1288834974657;
/** Création compte via snowflake user_id (UTC) — fallback si payload sans account_created_at. */
function snowflakeCreatedAt(uid){
  try {
    const i = BigInt(String(uid||"").trim());
    if (i <= 0n) return null;
    // ≈ bit_length ≥ 50
    if (i < (1n << 49n)) return null;
    const ms = Number((i >> 22n) + BigInt(TWITTER_EPOCH_MS));
    if (!Number.isFinite(ms)) return null;
    const d = new Date(ms);
    if (Number.isNaN(d.getTime())) return null;
    const y = d.getUTCFullYear();
    if (y < 2006 || d.getTime() > Date.now()) return null;
    const pad = n => String(n).padStart(2,"0");
    return `${y}-${pad(d.getUTCMonth()+1)}-${pad(d.getUTCDate())} ${pad(d.getUTCHours())}:${pad(d.getUTCMinutes())}:${pad(d.getUTCSeconds())} UTC`;
  } catch(e) { return null; }
}
function accountCreatedLabel(u){
  if (u && u.account_created_at) return String(u.account_created_at);
  return snowflakeCreatedAt(u && (u.id || u.user_id)) || "—";
}

function actorMetricsTable(users, usersExcluded){
  const renderRow = (u, excl) => {
    const ntw = u.n_tweets||0;
    const share = (u.share_rt != null) ? u.share_rt : (ntw ? (u.n_rt||0)/ntw : 0);
    const pct = Math.round(100*share);
    const created = accountCreatedLabel(u);
    const tag = excl ? `<span class="excl-tag" title="w sous l’ordre de grandeur de w₁ — hors analyses">exclu</span>` : "";
    return `<tr class="${excl?"actor-excl":""}">
      <td>${xLink(u.label)}${tag}<div class="cap">w=${Number(u.w||0).toFixed(3)}</div></td>
      <td class="num created-at" title="Snowflake user_id → création UTC">${esc(created)}</td>
      <td class="num">${fmt(ntw)}</td>
      <td class="num">${pct}%</td>
      <td class="num">${fmt(u.n_orig||0)}</td>
      <td><div class="bio" title="${esc(u.bio||"")}">${esc(u.bio||"—")}</div></td>
      <td>${excl?"—":fmtTop(u.top_rt_targets)}</td>
      <td>${excl?"—":fmtTop(u.top_mentions)}</td>
      <td>${excl?"—":fmtTop(u.top_hashtags, {hash:true})}</td>
      <td>${excl?"—":fmtTop(u.top_urls || u.top_domains, {web:true})}</td>
    </tr>`;
  };
  const retained = (users||[]).filter(u => !u.below_magnitude);
  const excluded = (usersExcluded||[]).length
    ? usersExcluded
    : (users||[]).filter(u => u.below_magnitude);
  const rows = [
    ...retained.map(u => renderRow(u, false)),
    ...excluded.map(u => renderRow(u, true)),
  ].join("");
  const note = excluded.length
    ? `<p class="cap" style="margin:8px 0 0">${excluded.length} compte(s) sous le seuil d’ordre de grandeur — affichés en grisé, exclus des pubs / comportements / réseau.</p>`
    : "";
  return `<table class="actor-metrics">
    <thead><tr>
      <th>Acteur</th><th>Création compte</th><th>Pubs</th><th>% RT</th><th>Propres</th><th>Bio</th>
      <th>Top 5 cibles RT</th><th>Top 5 mentions</th><th>Top 5 hashtags</th><th>Top 5 URLs</th>
    </tr></thead>
    <tbody>${rows || `<tr><td colspan="10" class="cap">Aucun acteur.</td></tr>`}</tbody>
  </table>${note}`;
}

function pubTypeLabel(p){
  const t = String(p.tweet_type||"").toLowerCase();
  if (t === "retweet" || p.is_rt) return ["RT", "rt"];
  if (t === "reply") return ["Reply", "orig"];
  if (t === "quote") return ["Quote", "orig"];
  return ["Original", "orig"];
}
function renderPubsPanel(el, c){
  if (!el) return;
  const pubs = c.pubs || {};
  const actors = pubs.actors || [];
  const objects = pubs.objects || [];
  if (!actors.length && !objects.length) {
    el.innerHTML = `<p class="pubs-empty">Publications non attachées — lancer <code>py -3.13 attach_publications.py --out &lt;run&gt;</code>.</p>`;
    return;
  }
  const state = { view:"actors", rt:"all", sort:"eng" };
  const paint = () => {
    let rows = state.view === "objects" ? objects.slice() : actors.slice();
    if (state.rt === "orig") rows = rows.filter(p => !p.is_rt && String(p.tweet_type||"").toLowerCase() !== "retweet");
    if (state.rt === "rt") rows = rows.filter(p => p.is_rt || String(p.tweet_type||"").toLowerCase() === "retweet");
    if (state.sort === "eng") rows.sort((a,b)=>(b.engagement||0)-(a.engagement||0));
    else if (state.sort === "date") rows.sort((a,b)=>String(b.created_at||"").localeCompare(String(a.created_at||"")));
    else if (state.sort === "likes") rows.sort((a,b)=>(b.like_count||0)-(a.like_count||0));
    const cards = rows.length ? rows.map(p => {
      const [lab, cls] = pubTypeLabel(p);
      const matches = (p.matched_objects||[]).map(m=>`<span class="match">${esc(m)}</span>`).join("");
      const tags = (p.hashtags||[]).slice(0,5).map(t=>`#${esc(t)}`).join(" ");
      const urls = (p.urls||[]).slice(0,2).map(u=>webLink(u)).join(" · ");
      const link = p.x_url ? `<a href="${esc(p.x_url)}" target="_blank" rel="noopener">ouvrir</a>` : "";
      return `<article class="pub-card">
        <div class="head">
          ${xLink(p.label||p.screen_name)}
          <span class="type ${cls}">${lab}</span>
          <span class="cap">${esc(p.created_at||"")}</span>
          <span class="eng">♥ ${fmt(p.like_count||0)} · RT ${fmt(p.retweet_count||0)} · 💬 ${fmt(p.reply_count||0)} · “ ${fmt(p.quote_count||0)}</span>
          ${link}
        </div>
        <p class="text">${esc(p.text||"")}</p>
        <div class="meta-row">${matches}${tags?`<span>${tags}</span>`:""}${urls?`<span>${urls}</span>`:""}${p.media_type?`<span>média ${esc(p.media_type)}</span>`:""}</div>
      </article>`;
    }).join("") : `<p class="pubs-empty">Aucune publication pour ce filtre.</p>`;
    el.querySelector(".pubs-list").innerHTML = cards;
    el.querySelectorAll("[data-rt]").forEach(b => b.classList.toggle("on", b.dataset.rt===state.rt));
    el.querySelectorAll("[data-view]").forEach(b => b.classList.toggle("on", b.dataset.view===state.view));
  };
  el.innerHTML = `
    <div class="pubs-toolbar">
      <div class="seg" role="group" aria-label="Source">
        <button type="button" data-view="actors" class="on">Acteurs retenus (${actors.length})</button>
        <button type="button" data-view="objects">Objets MID (${objects.length})</button>
      </div>
      <div class="seg" role="group" aria-label="RT">
        <button type="button" data-rt="all" class="on">Tous</button>
        <button type="button" data-rt="orig">Hors RT</button>
        <button type="button" data-rt="rt">RT seuls</button>
      </div>
      <label class="cap">Tri
        <select data-sort>
          <option value="eng">Engagements</option>
          <option value="date">Date</option>
          <option value="likes">Likes</option>
        </select>
      </label>
    </div>
    <div class="pubs-list"></div>`;
  el.querySelectorAll("[data-view]").forEach(b => b.onclick = () => { state.view = b.dataset.view; paint(); });
  el.querySelectorAll("[data-rt]").forEach(b => b.onclick = () => { state.rt = b.dataset.rt; paint(); });
  el.querySelector("[data-sort]").onchange = (e) => { state.sort = e.target.value; paint(); };
  paint();
}

function hbarPlot(elId, rows, color, labelKey="label", wKey="w", n=20){
  const el = document.getElementById(elId);
  if (!el) return;
  const slice = (rows||[]).slice(0, n);
  if (!slice.length) {
    el.style.height = "auto";
    el.innerHTML = `<div class="hbar-empty">Aucune variable retenue sur ce facteur (poids CP nuls ou sous seuil).</div>`;
    return;
  }
  const vals = slice.map(r => Number(r[wKey] != null ? r[wKey] : r.w) || 0);
  const maxV = Math.max(...vals, 1e-9);
  // HTML bars : labels longs (n-grammes) + @ / URLs — évite overflow Plotly hors grille
  el.style.height = "auto";
  el.innerHTML = `<div class="hbar-html">${slice.map(r => {
    const lab = r[labelKey] || r.id;
    const wv = Number(r[wKey] != null ? r[wKey] : r.w) || 0;
    const pct = Math.round(100 * wv / maxV);
    const name = entityLink(looksLikeWeb(r.id) && !xHandle(lab) ? (r.id || lab) : lab);
    return `<div class="row">
      <div title="${esc(String(lab||""))}">${name}</div>
      <div class="bartrack"><div class="barfill" style="width:${pct}%;background:${color||"var(--accent)"}"></div></div>
      <div class="w">${wv.toFixed(3)}</div>
    </div>`;
  }).join("")}</div>`;
}

function pca2d(rows){
  // rows: array of vectors (same dim). Return {x,y} per row.
  const n = rows.length, d = rows[0]?.length || 0;
  if (n < 2 || d < 1) return rows.map(()=>({x:0,y:0}));
  const mean = Array(d).fill(0);
  rows.forEach(r => r.forEach((v,j) => mean[j]+=v/n));
  const X = rows.map(r => r.map((v,j)=>v-mean[j]));
  // covariance d×d via Gram if d large: use n×n for component PCA (n=R small)
  const useGram = n <= d;
  if (useGram) {
    const G = Array.from({length:n},()=>Array(n).fill(0));
    for (let i=0;i<n;i++) for (let j=i;j<n;j++){
      let s=0; for (let k=0;k<d;k++) s+=X[i][k]*X[j][k];
      G[i][j]=G[j][i]=s;
    }
    // power iteration top-2 eigenvectors of G
    const eigs = [];
    let G2 = G.map(r=>r.slice());
    for (let e=0;e<2;e++){
      let v = Array(n).fill(0).map((_,i)=> (i===e?1:0.01));
      for (let it=0;it<40;it++){
        const nv = Array(n).fill(0);
        for (let i=0;i<n;i++) for (let j=0;j<n;j++) nv[i]+=G2[i][j]*v[j];
        const norm = Math.sqrt(nv.reduce((s,x)=>s+x*x,0))||1;
        v = nv.map(x=>x/norm);
      }
      const lam = v.reduce((s,_,i)=> s + v[i]*G2[i].reduce((t,g,j)=>t+g*v[j],0), 0);
      eigs.push({v, lam});
      for (let i=0;i<n;i++) for (let j=0;j<n;j++) G2[i][j] -= lam*v[i]*v[j];
    }
    return X.map((_,i)=>({x:eigs[0].v[i]*Math.sqrt(Math.abs(eigs[0].lam)||0),
                          y:eigs[1]?eigs[1].v[i]*Math.sqrt(Math.abs(eigs[1].lam)||0):0}));
  }
  return rows.map((r,i)=>({x:r[0]||0,y:r[1]||0}));
}

function componentUserMatrix(m){
  const z = m.heatmap?.z || [];
  const R = m.rank || (z[0]?.length||0);
  if (!z.length || R < 2) return null;
  const mats = [];
  for (let r=0;r<R;r++){
    const row = z.map(u => Number(u[r])||0);
    const n = Math.sqrt(row.reduce((s,x)=>s+x*x,0)) || 1;
    mats.push(row.map(x=>x/n));
  }
  return mats;
}

function cosineSim(a,b){
  let s=0; for (let i=0;i<a.length;i++) s+=a[i]*b[i];
  return s;
}

function paintMod(grain, key){
  const dk = domKey(grain, key);
  if (painted.has("mod-"+dk)) return;
  const m = poolOf(grain).find(x => x.key === key);
  if (!m) return;
  painted.add("mod-"+dk);

  // --- Temps (complet) ---
  const traces = (m.components||[]).map((c,i)=>({
    type:"scatter", mode:"lines+markers", name:"C"+c.id,
    x:(c.time||[]).map(d=>d.day), y:(c.time||[]).map(d=>d.w),
    line:{color:COLORS[i%COLORS.length], width:2}, marker:{size:5}
  }));
  if (m.coupled) {
    const arm2 = shortMidLabel(m.mid2_label) || "bras 2";
    (m.components||[]).forEach((c,i)=>{
      if (!c.time2) return;
      traces.push({
        type:"scatter", mode:"lines", name:"C"+c.id+" · "+arm2,
        x:c.time2.map(d=>d.day), y:c.time2.map(d=>d.w),
        line:{color:COLORS[i%COLORS.length], width:1.5, dash:"dot"}
      });
    });
  }
  Plotly.newPlot("time-"+dk, traces, {
    margin:{t:10,r:10,b:50,l:40}, paper_bgcolor:"#fff", plot_bgcolor:"#fff",
    xaxis:{tickangle:-35}, yaxis:{title:"poids"},
    legend:{orientation:"h", y:1.12}
  }, {responsive:true, displayModeBar:false});

  // --- Homogénéité composantes ---
  const mats = componentUserMatrix(m);
  if (mats && mats.length >= 2) {
    const coords = pca2d(mats);
    Plotly.newPlot("cpca-"+dk, [{
      type:"scatter", mode:"markers+text",
      x:coords.map(p=>p.x), y:coords.map(p=>p.y),
      text:mats.map((_,i)=>"C"+(i+1)), textposition:"top center",
      marker:{size:14, color:mats.map((_,i)=>COLORS[i%COLORS.length])}
    }], {
      margin:{t:20,r:10,b:40,l:40}, paper_bgcolor:"#fff",
      xaxis:{title:"PC1 composantes"}, yaxis:{title:"PC2"},
      annotations:[{
        xref:"paper", yref:"paper", x:0, y:1.08, showarrow:false, align:"left",
        text: (()=>{
          // mean off-diag cosine
          let s=0,c=0;
          for (let i=0;i<mats.length;i++) for (let j=i+1;j<mats.length;j++){ s+=cosineSim(mats[i],mats[j]); c++; }
          const mu = c? s/c : 0;
          return mu>=0.7 ? `Homogène (cos. moy. ${mu.toFixed(2)})` :
                 mu>=0.4 ? `Mixtes (cos. moy. ${mu.toFixed(2)})` :
                 `Hétérogène (cos. moy. ${mu.toFixed(2)})`;
        })()
      }]
    }, {responsive:true, displayModeBar:false});
    const zsim = mats.map((a,i)=> mats.map((b,j)=> i===j?1: +cosineSim(a,b).toFixed(3)));
    Plotly.newPlot("csim-"+dk, [{
      type:"heatmap", z:zsim,
      x:mats.map((_,i)=>"C"+(i+1)), y:mats.map((_,i)=>"C"+(i+1)),
      colorscale:[[0,"#f7fafb"],[0.5,"#7eb8b4"],[1,"#0f6e6a"]], zmin:0, zmax:1,
      hovertemplate:"%{y}–%{x} = %{z}<extra></extra>"
    }], {
      margin:{t:10,r:20,b:40,l:40}, paper_bgcolor:"#fff",
      yaxis:{autorange:"reversed"}
    }, {responsive:true, displayModeBar:false});
  } else {
    const elCpca = document.getElementById("cpca-"+dk);
    const elCsim = document.getElementById("csim-"+dk);
    if (elCpca) elCpca.innerHTML = "<p class='cap'>PCA composantes indisponible (heatmap trop courte).</p>";
    if (elCsim) elCsim.innerHTML = "";
  }

  const axG = axisMeta(m);
  Plotly.newPlot("gini-"+dk, [
    { type:"bar", name:"Gini "+axG.mode0, x:(m.components||[]).map(c=>"C"+c.id),
      y:(m.components||[]).map(c=>c.metrics?.gini_users??0), marker:{color:COLORS[0]} },
    { type:"bar", name:"Gini "+axG.mode1, x:(m.components||[]).map(c=>"C"+c.id),
      y:(m.components||[]).map(c=>c.metrics?.gini_mid??0), marker:{color:COLORS[1]} },
  ], {
    barmode:"group", margin:{t:10,r:10,b:30,l:40}, paper_bgcolor:"#fff",
    yaxis:{range:[0,1]}, legend:{orientation:"h", y:1.15}
  }, {responsive:true, displayModeBar:false});

  const pts = m.pca?.points || [];
  const maxMass = Math.max(...pts.map(p=>p.mass), 1e-9);
  const pcaTraces = [];
  for (let r=1; r<=m.rank; r++){
    const sub = pts.filter(p=>p.dom===r);
    pcaTraces.push({
      type:"scattergl", mode:"markers", name:"C"+r,
      x:sub.map(p=>p.x), y:sub.map(p=>p.y), text:sub.map(p=>"@"+p.sn),
      marker:{ color:COLORS[(r-1)%COLORS.length],
        size:sub.map(p=>5+12*Math.sqrt(p.mass/maxMass)), opacity:0.7 },
      hovertemplate:"%{text}<br>dom C%{customdata}<extra></extra>",
      customdata:sub.map(p=>p.dom)
    });
  }
  const ev = m.pca?.explained || [];
  Plotly.newPlot("pca-"+dk, pcaTraces, {
    margin:{t:20,r:10,b:40,l:40}, paper_bgcolor:"#fff",
    xaxis:{title:`PC1 (${((ev[0]||0)*100).toFixed(1)}%)`},
    yaxis:{title:`PC2 (${((ev[1]||0)*100).toFixed(1)}%)`},
    legend:{orientation:"h", y:1.08}
  }, {responsive:true, displayModeBar:false});

  const h = m.heatmap || {z:[], user_labels:[]};
  Plotly.newPlot("heat-"+dk, [{
    type:"heatmap", z:h.z, y:h.user_labels,
    x:Array.from({length:m.rank},(_,i)=>"C"+(i+1)),
    colorscale:[[0,"#f7fafb"],[0.5,"#7eb8b4"],[1,"#0f6e6a"]],
    hovertemplate:"%{y} · %{x} = %{z}<extra></extra>"
  }], {
    margin:{t:10,r:20,b:40,l:110}, paper_bgcolor:"#fff",
    yaxis:{autorange:"reversed", tickfont:{size:9}}
  }, {responsive:true, displayModeBar:false});

  // --- Phrases d’analyse (vue Temps = toutes les Ck) ---
  const phrasesEl = document.getElementById("phrases-"+dk);
  if (phrasesEl) {
    const blocks = (m.components||[]).map(c => {
      const html = renderLectureCard(c, m, {goto:true, dk});
      return html ? `<div id="phrase-${dk}-c${c.id}">${html}</div>` : "";
    }).filter(Boolean);
    phrasesEl.innerHTML = blocks.length
      ? `<h4>Lecture par composante</h4>${blocks.join("")}`
      : "";
    phrasesEl.querySelectorAll("[data-goto-c]").forEach(btn => {
      btn.onclick = () => {
        const tabs = document.getElementById("subtabs-"+dk);
        const target = tabs && tabs.querySelector(`.subtab[data-sub="c${btn.dataset.gotoC}"]`);
        if (target) target.click();
      };
    });
  }

  // --- Une page par composante : brief + qui/quoi d’abord, lourds en différé ---
  (m.components||[]).forEach((c, i) => {
    const col = COLORS[i % COLORS.length];
    fillCompBrief(dk, c, col, m.mid_label, m);
    const tTraces = [{
      type:"scatter", mode:"lines+markers", name:"C"+c.id,
      x:(c.time||[]).map(d=>d.day), y:(c.time||[]).map(d=>d.w),
      line:{color:col, width:2.5}, marker:{size:6}
    }];
    if (c.time2) {
      const arm2 = shortMidLabel(m.mid2_label) || "bras 2";
      const arm1 = shortMidLabel(m.mid_label) || "bras 1";
      tTraces[0].name = "C"+c.id+" · "+arm1;
      tTraces.push({
        type:"scatter", mode:"lines+markers", name:"C"+c.id+" · "+arm2,
        x:c.time2.map(d=>d.day), y:c.time2.map(d=>d.w),
        line:{color:col, width:1.8, dash:"dot"}, marker:{size:5}
      });
    }
    Plotly.newPlot(`ctime-${dk}-c${c.id}`, tTraces, {
      margin:{t:10,r:10,b:50,l:44}, paper_bgcolor:"#fff", plot_bgcolor:"#fff",
      xaxis:{tickangle:-35}, yaxis:{title:"poids"},
      showlegend:tTraces.length>1, legend:{orientation:"h", y:1.12}
    }, {responsive:true, displayModeBar:false});
    hbarPlot(`cusers-${dk}-c${c.id}`, c.users, col);
    hbarPlot(`cmid-${dk}-c${c.id}`, c.mid, col);
    const wrap2 = document.getElementById(`cmid2wrap-${dk}-c${c.id}`);
    const whoGraphs = document.querySelector(`#cwho-${dk}-c${c.id} .comp-graphs`);
    const whoSec = document.getElementById(`cwho-${dk}-c${c.id}`);
    if (whoSec) {
      const nMid = (c.mid||[]).length;
      let hint = "";
      if (nMid > 0 && nMid <= 3) {
        hint = `<p class="mid-sparse-hint">Facteur B très pauvre (${nMid} modalités) — typique des types média ; lire surtout MID₂ / émetteurs.</p>`;
      }
      const old = whoSec.querySelector(".mid-sparse-hint");
      if (old) old.remove();
      if (hint) {
        const title = whoSec.querySelector(".sec-title");
        if (title) title.insertAdjacentHTML("afterend", hint);
      }
    }
    if (wrap2) {
      if (c.mid2 && c.mid2.length) {
        wrap2.hidden = false;
        if (whoGraphs) whoGraphs.classList.add("has-mid2");
        hbarPlot(`cmid2-${dk}-c${c.id}`, c.mid2, COLORS[(i+1)%COLORS.length]);
      } else {
        wrap2.hidden = true;
        if (whoGraphs) whoGraphs.classList.remove("has-mid2");
      }
    }
    const behBox = document.getElementById(`cbeh-${dk}-c${c.id}`);
    if (behBox) behBox.innerHTML = behaviorTopsPanel(c.behavior_tops);
    wireCompFolds(grain, key, c, col, m);
  });
}

function shortMidLabel(lab){
  if (!lab) return "";
  return String(lab)
    .replace(/\s*\(tenseur\s*[12]\)\s*/ig, "")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, 28);
}

function formatLagChip(met){
  if (!met || met.lag_days==null) return "";
  const u = met.lag_unit || "j";
  let v = Number(met.lag_days);
  let lab = `${v} ${u}`;
  if (u === "h" && Math.abs(v) >= 24) {
    lab = `${v} h (≈ ${(v/24).toFixed(1)} j)`;
  }
  return `<span class="chip">Lag <b>${esc(lab)}</b></span>`;
}

function briefTopList(rows, n, {hash=false, web=false}={}){
  const slice = (rows||[]).slice(0, n);
  if (!slice.length) return `<li><span class="cap">—</span></li>`;
  return slice.map((x,i) => {
    let lab;
    if (hash) lab = "#"+esc(x.label);
    else if (web || looksLikeWeb(x.id || x.label)) lab = webLink(x.id || x.label);
    else lab = entityLink(x.label);
    const w = (x.w!=null) ? Number(x.w).toFixed(3) : (x.n!=null ? String(x.n) : "");
    return `<li><span class="rk">${i+1}</span><span>${lab}</span>${w?`<span class="w">${w}</span>`:""}</li>`;
  }).join("");
}

function compSignalPct(c){
  if (!c) return null;
  const v = c.signal_pct ?? c.metrics?.signal_pct;
  if (v==null || Number.isNaN(Number(v))) return null;
  return Math.round(Number(v) * 10) / 10;
}
function renderLectureCard(c, m, {goto=false, dk=""}={}){
  const lec = c.lecture || null;
  if (!lec && !(c.phrase_analyse)) return "";
  if (!lec) {
    return `<div class="comp-analyse"><div class="lec-head"><span class="tag">Lecture</span></div>
      <div class="lec-foot">${esc(c.phrase_analyse||"")}</div></div>`;
  }
  const pct = lec.pct!=null ? lec.pct : compSignalPct(c);
  const chipsU = (lec.emetteurs||[]).map(u => {
    const lab = entityLink(u.label);
    const sub = [u.hub?"dominant":"", u.role||""].filter(Boolean).join(" · ");
    return `<span class="lec-chip">${lab}${sub?`<span class="sub">${esc(sub)}</span>`:""}</span>`;
  }).join("") || `<span class="lec-chip">—</span>`;
  const chipsM = (items) => (items||[]).map(t => `<span class="lec-chip">${esc(t)}</span>`).join("") || `<span class="lec-chip">—</span>`;
  const mid2 = lec.mid2;
  return `<div class="comp-analyse">
    <div class="lec-head">
      <span class="tag">Lecture</span>
      <span class="lec-title">${esc(lec.titre||("C"+c.id))}</span>
      ${pct!=null?`<span class="lec-pct">${pct}% du signal</span>`:""}
    </div>
    <div class="lec-grid">
      <div class="lec-cell"><span class="lec-k">Quand</span><div class="lec-v">${esc(lec.quand||"—")}</div></div>
      <div class="lec-cell"><span class="lec-k">Émetteurs (facteur A)</span><div class="lec-chips">${chipsU}</div></div>
      <div class="lec-cell"><span class="lec-k">${esc((lec.mid1&&lec.mid1.label)||(m&&m.mid_label)||"Objets")}</span><div class="lec-chips">${chipsM(lec.mid1&&lec.mid1.items)}</div></div>
      ${mid2?`<div class="lec-cell"><span class="lec-k">${esc(mid2.label||"Bras 2")}</span><div class="lec-chips">${chipsM(mid2.items)}</div></div>`:""}
    </div>
    <div class="lec-foot">
      <div><b>Ce que ça dit</b> — ${esc(lec.implique||"")}</div>
      <div class="no"><b>Ce que ça ne dit pas</b> — ${esc(lec.nimplique||"")}</div>
    </div>
    ${goto?`<button type="button" class="goto-c" data-goto-c="${c.id}">Ouvrir C${c.id}</button>`:""}
  </div>`;
}
function fillCompBrief(dk, c, col, midLabel, m){
  const el = document.getElementById(`cbrief-${dk}-c${c.id}`);
  if (!el) return;
  const met = c.metrics || {};
  const midLab = midLabel || (m && m.mid_label) || "Objets";
  const mid2Lab = (m && m.mid2_label) || null;
  const pct = compSignalPct(c);
  const weak = c.weak_signal || (pct!=null && pct < 1);
  const relaxed = met.magnitude_relaxed || (c.behavior_tops||{}).magnitude_relaxed;
  const nRet = (c.users||[]).filter(u=>!u.below_magnitude).length;
  const mid2Chip = (c.mid2&&c.mid2.length)
    ? ` · ${c.mid2.length} ${esc(String(mid2Lab||"MID₂").toLowerCase())}`
    : "";
  const armCos = met.arm_cos;
  el.innerHTML = `
    ${weak?`<div class="comp-weak-banner">Rang faible (&lt;1&nbsp;% du signal Kruskal) — à lire avec prudence (bruit / résidu).</div>`:""}
    ${renderLectureCard(c, m)}
    <div class="comp-brief-kpis">
      <span class="chip" style="background:${col};color:#fff">C${c.id}</span>
      ${pct!=null?`<span class="comp-signal" title="Part du signal Kruskal |λ|/Σ|λ|">${pct}% du signal</span>`:""}
      ${c.label?`<span class="chip">${esc(c.label)}</span>`:""}
      <span class="chip">Pic <b>${esc(met.peak||"—")}</b></span>
      <span class="chip">Gini users <b>${met.gini_users??"—"}</b></span>
      <span class="chip">Gini mid <b>${met.gini_mid??"—"}</b></span>
      ${formatLagChip(met)}
      ${armCos!=null?`<span class="chip" title="Cosinus A bras1 ↔ A bras2 (après alignement de signe)">Accord bras <b>${armCos}</b></span>`:""}
      ${relaxed?`<span class="chip" title="Moins de 5 acteurs au seuil d’ordre de grandeur — top élargi">Seuil assoupli</span>`:""}
      <span class="chip">${nRet} acteurs retenus · ${(c.mid||[]).length} ${esc(midLab).toLowerCase()}${mid2Chip}</span>
      ${(c.users_excluded||[]).length?`<span class="chip" style="opacity:.75">${(c.users_excluded||[]).length} exclus (gris)</span>`:""}
    </div>
    <div class="comp-brief-cols${c.mid2&&c.mid2.length?" cols3":""}">
      <div>
        <h5>Top acteurs (coup d’œil)</h5>
        <ol>${briefTopList((c.users||[]).filter(u=>!u.below_magnitude), 5)}</ol>
      </div>
      <div>
        <h5>Top ${esc(midLab)} (coup d’œil)</h5>
        <ol>${briefTopList(c.mid, 5, {web:true})}</ol>
      </div>
      ${c.mid2&&c.mid2.length?`<div>
        <h5>Top ${esc(mid2Lab||"MID₂")} (coup d’œil)</h5>
        <ol>${briefTopList(c.mid2, 5, {web:true})}</ol>
      </div>`:""}
    </div>`;
}

function paintCompDeep(dk, c, col, m, kind){
  const flag = `deep-${dk}-c${c.id}-${kind}`;
  if (painted.has(flag)) {
    requestAnimationFrame(() => {
      if (kind==="sig") {
        [`csig-${dk}-c${c.id}`, `csig2-${dk}-c${c.id}`].forEach(id => {
          const el=document.getElementById(id); if (el) try{ Plotly.Plots.resize(el);}catch(e){}
        });
      } else if (kind==="net") {
        [`cnet-${dk}-c${c.id}`, `cnet2-${dk}-c${c.id}`].forEach(id => {
          const el=document.getElementById(id); if (el) try{ Plotly.Plots.resize(el);}catch(e){}
        });
      }
    });
    return;
  }
  painted.add(flag);
  if (kind === "sig") {
    const ax = axisMeta(m);
    paintSpatioSignature(`csig-${dk}-c${c.id}`, c, m.mid_label, col, ax);
    // Couplé : 2e signature sur MID₂ × temps bras 2
    if (m.coupled && (c.mid2||[]).length) {
      const c2 = Object.assign({}, c, {
        mid: c.mid2,
        time: (c.time2 && c.time2.length) ? c.time2 : c.time,
      });
      const ax2 = Object.assign({}, ax, { mode1: m.mid2_label || "MID₂" });
      paintSpatioSignature(`csig2-${dk}-c${c.id}`, c2, m.mid2_label, COLORS[1], ax2);
    }
  } else if (kind === "net") {
    const net = c.network || {};
    const net2 = c.network2 || null;
    const t1 = document.getElementById(`cnettitle-${dk}-c${c.id}`);
    const t2 = document.getElementById(`cnet2title-${dk}-c${c.id}`);
    const wrap2 = document.getElementById(`cnet2wrap-${dk}-c${c.id}`);
    const pair = document.getElementById(`cnetpair-${dk}-c${c.id}`);
    if (t1) t1.textContent = net.mode_label || (m.mid_label || "Bras 1");
    const leg = document.getElementById(`cnetleg-${dk}-c${c.id}`);
    if (leg) {
      leg.innerHTML = `
        <span><span class="sw" style="background:#1a7a72"></span>${esc(net.mode_label||"lien tenseur")}</span>
        <span><span class="dot" style="background:#c47a1a"></span>Taille ∝ degré · couleur ∝ poids CP</span>
        <span class="cap">${net.n_edges||0} liens · ${net.n_isolated||0} isolés</span>`;
    }
    paintNetwork(`cnet-${dk}-c${c.id}`, net, col, "arm1");
    if (net2 && (net2.nodes||[]).length) {
      if (pair) pair.classList.add("dual");
      if (wrap2) wrap2.hidden = false;
      if (t2) t2.textContent = net2.mode_label || (m.mid2_label || "Bras 2");
      const leg2 = document.getElementById(`cnet2leg-${dk}-c${c.id}`);
      if (leg2) {
        leg2.innerHTML = `
          <span><span class="sw" style="background:#3d5a80"></span>${esc(net2.mode_label||"lien bras 2")}</span>
          <span><span class="dot" style="background:#7b4b94"></span>Taille ∝ degré · couleur ∝ poids CP</span>
          <span class="cap">${net2.n_edges||0} liens · ${net2.n_isolated||0} isolés</span>`;
      }
      paintNetwork(`cnet2-${dk}-c${c.id}`, net2, col, "arm2");
    } else if (wrap2) {
      wrap2.hidden = true;
      if (pair) pair.classList.remove("dual");
    }
  } else if (kind === "actors") {
    const actorsBox = document.getElementById(`cactors-${dk}-c${c.id}`);
    if (actorsBox) actorsBox.innerHTML = actorMetricsTable(c.users, c.users_excluded);
    renderPubsPanel(document.getElementById(`cpubs-${dk}-c${c.id}`), c);
  }
}

function wireCompFolds(grain, key, c, col, m){
  const dk = domKey(grain, key);
  const map = {
    sig: document.getElementById(`csig-fold-${dk}-c${c.id}`),
    net: document.getElementById(`cnet-fold-${dk}-c${c.id}`),
    actors: document.getElementById(`cact-fold-${dk}-c${c.id}`),
  };
  Object.entries(map).forEach(([kind, fold]) => {
    if (!fold || fold.dataset.wired) return;
    fold.dataset.wired = "1";
    if (fold.tagName === "DETAILS") {
      fold.addEventListener("toggle", () => {
        if (!fold.open) return;
        paintCompDeep(dk, c, col, m, kind);
      });
    }
    // Couplé (SECTION) : paint différé dans showSub(Ck) — évite 5× réseaux au chargement
  });
  // Liens nav : ouvrir le fold cible (simples) ou peindre (couplés)
  const root = document.getElementById(`panel-mod-${dk}`);
  root?.querySelectorAll(`a[href^="#csig-fold-${dk}-c${c.id}"], a[href^="#cnet-fold-${dk}-c${c.id}"], a[href^="#cact-fold-${dk}-c${c.id}"]`)
    .forEach(a => {
      a.addEventListener("click", () => {
        const id = (a.getAttribute("href")||"").slice(1);
        const fold = document.getElementById(id);
        if (fold && fold.tagName === "DETAILS" && !fold.open) fold.open = true;
        if (fold && fold.tagName !== "DETAILS") {
          const kind = fold.dataset.deep;
          if (kind) paintCompDeep(dk, c, col, m, kind);
        }
      });
    });
}

fillMeta();
buildConfigsPanel();
buildHelpPanel();
buildModSections();
buildTabbar();
document.getElementById("helpBtn")?.addEventListener("click", () => showTab("help"));
const boot = (location.hash || "#synthese").replace(/^#/, "") || "synthese";
const bootOk = [...document.querySelectorAll("[data-tab]")].some(el => el.dataset.tab === boot)
  || rankedDay.some(m => ("mod-"+m.key) === boot)
  || (HAS_HOUR && rankedHour.some(m => ("mod-hour-"+m.key) === boot));
showTab(bootOk ? boot : "synthese");
</script>
</body>
</html>
"""

MOD_RAPPORT_TMPL = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HEAT · Rapport __KEY__</title>
<script src="plotly.min.js"></script>
<style>
:root {
  --bg:#e8eef2; --card:#fff; --ink:#14212b; --muted:#5a6570; --line:#d0dae3;
  --accent:#0f6e6a; --accent2:#1f4e79; --soft:#f4f8f9;
}
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--ink);
  font:15px/1.5 "Segoe UI",system-ui,sans-serif; }
.topbar {
  background:linear-gradient(135deg,#14323f,#0f6e6a); color:#f4faf9;
  padding:14px 22px; display:flex; gap:12px; flex-wrap:wrap; align-items:center;
}
.topbar h1 { margin:0; font:600 18px/1.2 Georgia,serif; flex:1; }
.topbar a { color:#e8f6f5; font-size:12px; padding:5px 10px; border-radius:999px;
  border:1px solid rgba(255,255,255,.25); text-decoration:none; }
.wrap { max-width:1100px; margin:0 auto; padding:18px 16px 50px; }
.panel { background:var(--card); border:1px solid var(--line); border-radius:12px;
  padding:14px; margin-bottom:14px; }
.kpi { display:grid; grid-template-columns:repeat(4,1fr); gap:10px; }
@media (max-width:800px){ .kpi { grid-template-columns:1fr 1fr; } }
.kpi .box { background:var(--soft); border:1px solid var(--line); border-radius:10px; padding:10px; }
.kpi .v { font:650 22px/1.1 Georgia,serif; color:var(--accent); }
.kpi .l { font-size:11px; color:var(--muted); margin-top:4px; }
.plot { width:100%; height:380px; }
.plot.tall { height:480px; }
.grid2 { display:grid; grid-template-columns:1fr 1fr; gap:12px; }
@media (max-width:900px){ .grid2 { grid-template-columns:1fr; } }
.cap { color:var(--muted); font-size:12px; }
table { width:100%; border-collapse:collapse; font-size:13px; }
th,td { padding:6px 8px; border-bottom:1px solid #eef2f6; text-align:left; }
th { color:var(--muted); font-size:11px; text-transform:uppercase; }
.barwrap { background:#edf2f5; border-radius:99px; height:7px; overflow:hidden; }
.bar { height:100%; background:var(--accent); }
.chip { display:inline-block; background:#d8efed; color:var(--accent); font-weight:650;
  font-size:12px; border-radius:999px; padding:3px 10px; }
.comp { border:1px solid var(--line); border-radius:10px; padding:12px; margin:10px 0; background:var(--soft); }
.modes-formula {
  font:700 15px/1.35 ui-monospace,Consolas,monospace;
  background:#14323f; color:#e8f6f5; padding:10px 14px; border-radius:10px; margin:0 0 10px;
}
.modes-formula .op { color:#7eb8b4; margin:0 .15em; }
a.x-link, [data-x-user], a.web-link {
  color:var(--accent2) !important; font-weight:700; text-decoration:underline;
  text-underline-offset:2px; cursor:pointer; pointer-events:auto !important; position:relative; z-index:2;
}
a.x-link:hover, [data-x-user]:hover, a.web-link:hover { color:var(--accent) !important; }
a.web-link { font-weight:600; word-break:break-all; }
.hbar-html { display:flex; flex-direction:column; gap:5px; padding:4px 2px 8px; max-height:480px; overflow:auto; }
.hbar-html .row {
  display:grid; grid-template-columns:minmax(140px,42%) 1fr 52px; gap:8px; align-items:center;
  font-size:12.5px;
}
.hbar-html .row > div:first-child {
  overflow:hidden; text-overflow:ellipsis; white-space:nowrap; min-width:0;
}
.hbar-empty {
  display:flex; align-items:center; justify-content:center; min-height:120px;
  padding:16px; color:var(--muted); font-size:13px; text-align:center;
  background:var(--soft); border-radius:10px; border:1px dashed var(--line);
}
.hbar-html .bartrack { background:#edf2f5; border-radius:99px; height:8px; overflow:hidden; }
.hbar-html .barfill { height:100%; border-radius:99px; background:var(--accent); }
.hbar-html .w { font-variant-numeric:tabular-nums; color:var(--muted); text-align:right; }
.x-chips { display:flex; flex-wrap:wrap; gap:6px; margin:8px 0 4px; }
.x-chips a.x-link {
  display:inline-block; background:#eef6f5; padding:3px 9px; border-radius:999px;
  font-size:12px; text-decoration:none;
}
.x-chips a.x-link:hover { background:#d8efed; }
.subtabs { display:flex; flex-wrap:wrap; gap:6px; margin:0 0 12px; }
.subtab {
  appearance:none; border:1px solid var(--line); background:var(--soft); color:var(--ink);
  font:650 12px/1 "Segoe UI",system-ui,sans-serif; padding:7px 12px; border-radius:999px; cursor:pointer;
}
.subtab.on { background:var(--accent); border-color:var(--accent); color:#fff; }
.subtab .pct { margin-left:4px; font-weight:600; opacity:.85; font-variant-numeric:tabular-nums; }
.comp-signal {
  font:650 12px/1 "Segoe UI",system-ui,sans-serif; color:var(--accent);
  background:#e8f6f5; border:1px solid #c5e4e1; border-radius:999px; padding:4px 10px;
}
table.actor-metrics tr.actor-excl { opacity:.55; background:#f3f5f7; }
table.actor-metrics tr.actor-excl td { color:#6b7280; }
table.actor-metrics .excl-tag {
  display:inline-block; margin-left:6px; font-size:10px; font-weight:650;
  color:#6b7280; background:#e5e7eb; border-radius:999px; padding:1px 7px;
}
.pubs-panel { margin-top:12px; }
.pubs-toolbar { display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin:0 0 10px; }
.pubs-toolbar .seg { display:inline-flex; border:1px solid var(--line); border-radius:999px; overflow:hidden; }
.pubs-toolbar .seg button {
  appearance:none; border:0; background:#fff; color:var(--ink); cursor:pointer;
  font:650 11px/1 "Segoe UI",system-ui,sans-serif; padding:6px 10px;
}
.pubs-toolbar .seg button.on { background:var(--accent); color:#fff; }
.pubs-toolbar select {
  font:650 12px/1.2 "Segoe UI",system-ui,sans-serif; border:1px solid var(--line);
  border-radius:8px; padding:5px 8px; background:#fff;
}
.pubs-list { display:flex; flex-direction:column; gap:8px; max-height:560px; overflow:auto; }
.pub-card { border:1px solid var(--line); border-radius:10px; background:#fff; padding:10px 12px; }
.pub-card .head { display:flex; flex-wrap:wrap; gap:6px 10px; align-items:baseline; margin:0 0 6px; font-size:12.5px; }
.pub-card .type { font:650 11px/1 "Segoe UI",system-ui,sans-serif; border-radius:999px; padding:3px 8px; background:#eef2f6; color:var(--muted); }
.pub-card .type.rt { background:#f3e8e8; color:#9a3412; }
.pub-card .type.orig { background:#e8f6f5; color:var(--accent); }
.pub-card .eng { font-variant-numeric:tabular-nums; color:var(--muted); font-size:11.5px; }
.pub-card .text { white-space:pre-wrap; font-size:13px; line-height:1.45; margin:0 0 6px; }
.pub-card .meta-row { display:flex; flex-wrap:wrap; gap:6px; font-size:11.5px; color:var(--muted); }
.pub-card .match { background:#fff7ed; color:#9a3412; border-radius:999px; padding:2px 8px; font-weight:650; }
.pubs-empty { color:var(--muted); font-size:13px; padding:8px 0; }
.subpanel[hidden] { display:none !important; }
.comp-diag { display:flex; flex-wrap:wrap; gap:8px; margin:0 0 12px; }
.comp-brief {
  background:linear-gradient(180deg,#f7fbfb 0%,#fff 70%);
  border:1px solid var(--line); border-radius:12px; padding:12px 14px; margin:0 0 12px;
}
.comp-brief-kpis { display:flex; flex-wrap:wrap; gap:8px; margin:0 0 10px; }
.comp-brief-cols { display:grid; grid-template-columns:1fr 1fr; gap:12px; }
@media (max-width:800px){ .comp-brief-cols { grid-template-columns:1fr; } }
.comp-brief-cols h5 { margin:0 0 6px; font-size:11px; text-transform:uppercase; letter-spacing:.04em; color:var(--muted); }
.comp-brief-cols ol { margin:0; padding:0; list-style:none; font-size:13px; }
.comp-brief-cols li { display:flex; gap:8px; align-items:baseline; padding:3px 0; border-bottom:1px solid #eef2f6; }
.comp-brief-cols .rk { flex:0 0 1.2em; font-weight:700; color:var(--muted); }
.comp-brief-cols .w { margin-left:auto; font-variant-numeric:tabular-nums; color:var(--muted); font-size:12px; }
.comp-graphs { display:grid; grid-template-columns:1fr; gap:12px; }
.comp-graphs > div { min-width:0; overflow:hidden; }
.comp-graphs.who-first .plot-time { order:3; }
.subtab.comp-tab.weak { opacity:.55; border-style:dashed; }
.comp-weak-banner {
  margin:0 0 10px; padding:8px 12px; border-radius:10px;
  background:#fff7ed; border:1px solid #fed7aa; color:#9a3412; font-size:13px;
}
.comp-analyse {
  margin:0 0 14px; padding:0; border-radius:12px;
  background:#fff; border:1px solid var(--line);
  overflow:hidden; font-size:13.5px; line-height:1.45; color:var(--ink);
}
.comp-analyse .lec-head {
  display:flex; flex-wrap:wrap; gap:8px 12px; align-items:center;
  padding:10px 14px; background:#f3f7f8; border-bottom:1px solid var(--line);
}
.comp-analyse .lec-head .tag {
  margin:0; font:650 10px/1 "Segoe UI",system-ui,sans-serif;
  text-transform:uppercase; letter-spacing:.04em; color:var(--muted);
}
.comp-analyse .lec-head .lec-title { font:650 14px/1.25 "Segoe UI",system-ui,sans-serif; }
.comp-analyse .lec-head .lec-pct {
  margin-left:auto; font:650 12px/1 "Segoe UI",system-ui,sans-serif;
  color:#0f6e6a; background:#e7f3f2; padding:4px 8px; border-radius:999px;
}
.comp-analyse .lec-grid {
  display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:0;
  border-bottom:1px solid var(--line);
}
.comp-analyse .lec-cell { padding:10px 14px; border-right:1px solid var(--line); min-width:0; }
.comp-analyse .lec-cell:last-child { border-right:0; }
.comp-analyse .lec-k {
  display:block; margin:0 0 6px; font:650 10px/1 "Segoe UI",system-ui,sans-serif;
  text-transform:uppercase; letter-spacing:.04em; color:var(--muted);
}
.comp-analyse .lec-v { font-size:13px; }
.comp-analyse .lec-chips { display:flex; flex-wrap:wrap; gap:5px; }
.comp-analyse .lec-chip {
  display:inline-block; max-width:100%; padding:3px 8px; border-radius:8px;
  background:#f3f7f8; border:1px solid #e2e8ee; font-size:12px; line-height:1.35;
  overflow-wrap:anywhere;
}
.comp-analyse .lec-chip .sub { display:block; font-size:10px; color:var(--muted); font-weight:500; }
.comp-analyse .lec-foot { padding:10px 14px; background:#fafbfc; font-size:12.5px; color:#3d4a54; }
.comp-analyse .lec-foot b { color:var(--ink); }
.comp-analyse .lec-foot .no {
  margin-top:6px; padding-top:6px; border-top:1px dashed #e2e8ee; color:#7a3b12;
}
.comp-analyse .goto-c {
  display:inline-block; margin:0 0 10px 14px; border:0; background:transparent;
  color:var(--accent, #0f6e6a); font:650 12px/1.2 "Segoe UI",system-ui,sans-serif;
  cursor:pointer; padding:0; text-decoration:underline;
}
.mid-sparse-hint { margin:0 0 8px; font-size:12px; color:var(--muted); }
.comp-brief-cols.cols3 { grid-template-columns:1fr 1fr 1fr; }
@media (max-width:1100px){ .comp-brief-cols.cols3 { grid-template-columns:1fr 1fr; } }
@media (min-width:900px){
  .comp-graphs { grid-template-columns:1fr 1fr; }
  .comp-graphs.has-mid2 { grid-template-columns:repeat(3, minmax(0, 1fr)); }
  .comp-graphs.has-mid2 > div:nth-child(3) { grid-column:auto; }
  .comp-graphs .plot-time { grid-column:1 / -1; }
}
@media (max-width:1100px) and (min-width:900px){
  .comp-graphs.has-mid2 { grid-template-columns:1fr 1fr; }
  .comp-graphs.has-mid2 > div:nth-child(3) { grid-column:1 / -1; }
}
details.comp-fold { border:1px solid var(--line); border-radius:12px; margin:12px 0; padding:0; background:#fff; }
details.comp-fold > summary {
  cursor:pointer; list-style:none; padding:10px 14px; font:650 13px/1.3 "Segoe UI",system-ui,sans-serif;
}
details.comp-fold > summary::-webkit-details-marker { display:none; }
details.comp-fold .fold-body { padding:0 14px 14px; }
details.comp-fold .hint { margin-left:8px; font-weight:500; font-size:11px; color:var(--muted); }
.actor-metrics-wrap {
  overflow:auto; max-height:560px; border:1px solid var(--line); border-radius:10px; margin-top:10px;
}
table.actor-metrics { width:100%; border-collapse:collapse; font-size:12px; min-width:980px; }
table.actor-metrics th, table.actor-metrics td {
  padding:7px 8px; border-bottom:1px solid #eef2f6; text-align:left; vertical-align:top;
}
table.actor-metrics th {
  position:sticky; top:0; background:#f4f8f9; color:var(--muted);
  font-size:10px; text-transform:uppercase; letter-spacing:.04em; z-index:1;
}
table.actor-metrics td.num { font-variant-numeric:tabular-nums; white-space:nowrap; }
table.actor-metrics td.created-at {
  font-variant-numeric:tabular-nums; white-space:nowrap; font-size:11px; color:var(--muted);
}
table.actor-metrics .bio {
  max-width:220px; color:var(--muted); font-size:11.5px; line-height:1.35;
  display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden;
}
table.actor-metrics .toplist { margin:0; padding:0; list-style:none; line-height:1.35; }
table.actor-metrics .toplist li { white-space:nowrap; }
.behavior-tops {
  display:grid; grid-template-columns:repeat(4,1fr); gap:10px;
  margin:10px 0 4px; padding:12px; background:var(--soft);
  border:1px solid var(--line); border-radius:12px;
}
@media (max-width:980px){ .behavior-tops { grid-template-columns:1fr 1fr; } }
.behavior-tops .col h5 {
  margin:0 0 6px; font-size:11px; text-transform:uppercase; letter-spacing:.04em; color:var(--muted);
}
.behavior-tops ul { margin:0; padding:0; list-style:none; font-size:12.5px; line-height:1.4; }
.behavior-tops li { margin:0 0 3px; }
.behavior-tops .meta { grid-column:1/-1; font-size:12px; color:var(--muted); margin:0; }
.sig-block {
  background:var(--card); border:1px solid var(--line); border-radius:12px;
  padding:12px 14px; margin:14px 0 8px;
}
.sig-block h4 { margin:0 0 2px; font:600 15px/1.3 Georgia,serif; color:var(--ink); }
.sig-block .sig-sub { margin:0 0 8px; color:var(--muted); font-size:12px; }
.plot.sig-plot { height:420px; border:1px solid var(--line); border-radius:10px; background:#fbfcfd; }
.plot.net-plot { height:460px; border:1px solid var(--line); border-radius:14px; background:linear-gradient(165deg,#f7faf9 0%,#f3f6f8 100%); }
.net-pair { display:grid; grid-template-columns:1fr; gap:14px; }
@media (min-width:980px){ .net-pair.dual { grid-template-columns:1fr 1fr; } }
.net-pane { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:10px 12px 8px; min-width:0; }
.net-pane h5 { margin:0 0 6px; font:600 13px/1.3 Georgia,serif; color:var(--ink); }
.net-legend { display:flex; flex-wrap:wrap; gap:10px 16px; margin:0 0 8px; font-size:12px; color:var(--muted); }
.net-legend .sw { display:inline-block; width:18px; height:3px; border-radius:2px; margin-right:6px; vertical-align:middle; }
</style>
</head>
<body>
<div class="topbar">
  <h1 id="title">Rapport</h1>
  <a href="rapport.html">Rapport complet</a>
  <a href="index.html">Explorateur</a>
</div>
<div class="wrap">
  <section class="panel">
    <div class="modes-formula" id="modesBox"></div>
    <p id="blurb" class="cap"></p>
    <div class="kpi" id="kpi"></div>
  </section>
  <section class="panel">
    <h3>Acteurs révélés (agrégat toutes composantes)</h3>
    <p class="cap">Comptes à forte masse CP + comportements corpus (cibles RT, hashtags, URLs).</p>
    <div id="actorsAgg"></div>
  </section>
  <section class="panel">
    <h3>Objets MID agrégés</h3>
    <div id="midsAgg"></div>
  </section>
  <section class="panel">
    <h3>Temporalité des rangs</h3>
    <div id="timePlot" class="plot"></div>
  </section>
  <section class="panel grid2">
    <div><h3>PCA user</h3><div id="pcaPlot" class="plot tall"></div></div>
    <div><h3>Heatmap</h3><div id="heatPlot" class="plot tall"></div></div>
  </section>
  <section class="panel">
    <h3>Gini par rang</h3>
    <div id="giniPlot" class="plot"></div>
  </section>
  <section class="panel">
    <h3>Composantes — 3 facteurs</h3>
    <p class="cap">Chaque onglet Ck : profil temporel × top acteurs × top objets.</p>
    <div class="subtabs" id="compTabs"></div>
    <div id="comps"></div>
  </section>
</div>
<script src="data.js"></script>
<script>
const KEY = "__KEY__";
const DATA = window.HEAT_CP;
const COLORS = ["#0f6e6a","#1f4e79","#9a3412","#5b4b8a","#2f6b3a","#a15c00","#0e7490","#7f1d1d"];
const m = DATA.modalities.find(x => x.key === KEY);
if (!m) document.body.innerHTML = "<p>Modalité absente du payload.</p>";
else {
  const fmt = n => Number(n).toLocaleString("fr-FR");
  const tlab = DATA.meta.time_bin_fr || "temps";
  const MODES = {
    uut:`émetteur × cible RT × ${tlab}`, uurlt:`émetteur × URL × ${tlab}`,
    uudom:`émetteur × domaine × ${tlab}`, uht:`émetteur × hashtag × ${tlab}`,
    ubigram:`émetteur × n-gramme × ${tlab}`, utrigram:`émetteur × trigramme × ${tlab}`,
    ubigram_orig:`émetteur × n-gramme (hors RT) × ${tlab}`,
    utrigram_orig:`émetteur × trigramme (hors RT) × ${tlab}`,
    uurlt_orig:`émetteur × URL (hors RT) × ${tlab}`,
    uudom_orig:`émetteur × domaine (hors RT) × ${tlab}`,
    uht_orig:`émetteur × hashtag (hors RT) × ${tlab}`,
    ucort:`émetteur × publication cible co-RT × ${tlab}`, ucd:`émetteur × jour création × ${tlab}`,
    ucdrt:`émetteur × jour création × cible RT`, ucdng:`émetteur × jour création × n-gramme`,
    ubio:`émetteur × n-gramme bio × ${tlab}`, ubio_ht:`émetteur × hashtag bio × ${tlab}`,
    uname:`émetteur × token display name × ${tlab}`,
    umed_orig:`émetteur × type média (hors RT) × ${tlab}`,
    umedurl_orig:`émetteur × URL média (hors RT) × ${tlab}`,
    coupled_cort_ubigram_orig:`(émetteur × n-gramme hors RT × ${tlab})  ∥  (émetteur × publication cible co-RT × ${tlab})`,
    coupled_cort_utrigram_orig:`(émetteur × trigramme hors RT × ${tlab})  ∥  (émetteur × publication cible co-RT × ${tlab})`,
    coupled_ucd_uut:`(émetteur × jour création × ${tlab})  ∥  (émetteur × cible RT × ${tlab})`,
    coupled_ucd_ucort:`(émetteur × jour création × ${tlab})  ∥  (émetteur × publication cible co-RT × ${tlab})`,
    coupled_ubio_ucort:`(émetteur × n-gramme bio × ${tlab})  ∥  (émetteur × publication cible co-RT × ${tlab})`,
    coupled_umed_ucort:`(émetteur × type média hors RT × ${tlab})  ∥  (émetteur × publication cible co-RT × ${tlab})`,
    coupled_umed_ubigram_orig:`(émetteur × type média hors RT × ${tlab})  ∥  (émetteur × n-gramme hors RT × ${tlab})`,
    coupled_ubigram_uurlt:`(émetteur × n-gramme × ${tlab})  ∥  (émetteur × URL × ${tlab})`,
    coupled_ucort_uurlt_orig:`(émetteur × publication cible co-RT × ${tlab})  ∥  (émetteur × URL (hors RT) × ${tlab})`,
    coupled_ucd_ubio:`(émetteur × jour création × ${tlab})  ∥  (émetteur × n-gramme bio × ${tlab})`,
    coupled_uurlt_ucort:`(émetteur × URL × ${tlab})  ∥  (émetteur × publication cible co-RT × ${tlab})`,
    coupled_uht_umed_orig:`(émetteur × hashtag × ${tlab})  ∥  (émetteur × type média (hors RT) × ${tlab})`,
    coupled_uut_uurlt:`(émetteur × URL × ${tlab})  ∥  (émetteur × cible RT × ${tlab})`,
    coupled_uut_ubigram:`(émetteur × n-gramme × ${tlab})  ∥  (émetteur × cible RT × ${tlab})`,
  };
  function esc(s){
    return String(s??"").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c]));
  }
  function xHandle(label){
    let s = String(label ?? "").trim().replace(/[\u200b-\u200d\ufeff]/g, "");
    let mm = s.match(/^@([A-Za-z0-9_]{1,50})\b/);
    if (mm) return mm[1];
    mm = s.match(/^([A-Za-z0-9_]{1,50})$/);
    return mm ? mm[1] : null;
  }
  function xUrl(handle){ return "https://x.com/" + encodeURIComponent(handle); }
  function xLink(label){
    const h = xHandle(label);
    if (!h) return esc(label);
    return `<a class="x-link" data-x-user="${esc(h)}" href="${xUrl(h)}" target="_blank" rel="noopener noreferrer">@${esc(h)}</a>`;
  }
  function openX(handleOrLabel){
    const h = xHandle(handleOrLabel) || (String(handleOrLabel||"").match(/^[A-Za-z0-9_]{1,50}$/) ? handleOrLabel : null);
    if (!h) return false;
    window.open(xUrl(h), "_blank", "noopener,noreferrer");
    return true;
  }
  function looksLikeWeb(label){
    const s = String(label ?? "").trim();
    if (!s || s.startsWith("@") || s.startsWith("#")) return false;
    if (/^https?:\/\//i.test(s)) return true;
    return /^[a-z0-9]([a-z0-9.-]*[a-z0-9])?\.[a-z]{2,}([/:?#].*)?$/i.test(s);
  }
  function webHref(label){
    const s = String(label ?? "").trim();
    if (/^https?:\/\//i.test(s)) return s;
    return "https://" + s.replace(/^\/+/, "");
  }
  function webLink(label){
    if (!looksLikeWeb(label)) return esc(label);
    const href = webHref(label);
    return `<a class="web-link" href="${esc(href)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>`;
  }
  function entityLink(label){
    if (xHandle(label)) return xLink(label);
    if (looksLikeWeb(label)) return webLink(label);
    return esc(label);
  }
  function renderLectureCard(c, m){
    const lec = c.lecture || null;
    if (!lec && !(c.phrase_analyse)) return "";
    if (!lec) {
      return `<div class="comp-analyse"><div class="lec-head"><span class="tag">Lecture</span></div>
        <div class="lec-foot">${esc(c.phrase_analyse||"")}</div></div>`;
    }
    const pct = lec.pct ?? c.signal_pct ?? c.metrics?.signal_pct;
    const chipsU = (lec.emetteurs||[]).map(u => {
      const lab = entityLink(u.label);
      const sub = [u.hub?"dominant":"", u.role||""].filter(Boolean).join(" · ");
      return `<span class="lec-chip">${lab}${sub?`<span class="sub">${esc(sub)}</span>`:""}</span>`;
    }).join("") || `<span class="lec-chip">—</span>`;
    const chipsM = (items) => (items||[]).map(t => `<span class="lec-chip">${esc(t)}</span>`).join("") || `<span class="lec-chip">—</span>`;
    const mid2 = lec.mid2;
    return `<div class="comp-analyse">
      <div class="lec-head">
        <span class="tag">Lecture</span>
        <span class="lec-title">${esc(lec.titre||("C"+c.id))}</span>
        ${pct!=null?`<span class="lec-pct">${pct}% du signal</span>`:""}
      </div>
      <div class="lec-grid">
        <div class="lec-cell"><span class="lec-k">Quand</span><div class="lec-v">${esc(lec.quand||"—")}</div></div>
        <div class="lec-cell"><span class="lec-k">Émetteurs (facteur A)</span><div class="lec-chips">${chipsU}</div></div>
        <div class="lec-cell"><span class="lec-k">${esc((lec.mid1&&lec.mid1.label)||m.mid_label||"Objets")}</span><div class="lec-chips">${chipsM(lec.mid1&&lec.mid1.items)}</div></div>
        ${mid2?`<div class="lec-cell"><span class="lec-k">${esc(mid2.label||"Bras 2")}</span><div class="lec-chips">${chipsM(mid2.items)}</div></div>`:""}
      </div>
      <div class="lec-foot">
        <div><b>Ce que ça dit</b> — ${esc(lec.implique||"")}</div>
        <div class="no"><b>Ce que ça ne dit pas</b> — ${esc(lec.nimplique||"")}</div>
      </div>
    </div>`;
  }
  const modes = m.modes || MODES[m.key] || m.label || m.key;
  document.getElementById("title").textContent = modes + " · " + m.key;
  document.getElementById("modesBox").innerHTML = modes
    .replace(/×/g,'<span class="op">×</span>').replace(/∥/g,'<span class="op">∥</span>');
  document.getElementById("blurb").textContent = m.blurb || "";
  document.getElementById("kpi").innerHTML = [
    ["Users", fmt(m.n_users)], ["Mid", fmt(m.n_mid)],
    [tlab.charAt(0).toUpperCase()+tlab.slice(1)+"s", fmt(m.n_days)],
    ["Rang", "R="+m.rank],
  ].map(([l,v]) => `<div class="box"><div class="v">${v}</div><div class="l">${l}</div></div>`).join("");

  const agg = m.aggregate || {};
  document.getElementById("actorsAgg").innerHTML = (agg.top_actors||[]).slice(0,15).map(a => {
    const rt = (a.top_rt_targets||[]).map(x=>`${xLink(x.label)} (${x.n})`).join(", ") || "—";
    const ht = (a.top_hashtags||[]).map(x=>`#${esc(x.label)} (${x.n})`).join(", ") || "—";
    const urls = (a.top_urls||a.top_domains||[]).map(x=>`${webLink(x.id||x.label)} (${x.n})`).join(", ") || "—";
    return `<div class="comp"><div><span class="chip">${xLink(a.label)}</span> Σw=${a.w_sum} · dom C${a.dom_comp}</div>
      <p class="cap">tweets ${fmt(a.n_tweets)} · RT ${fmt(a.n_rt)} · propres ${fmt(a.n_orig)} · comps [${(a.in_comps||[]).join(", ")}]</p>
      <p><b>Cibles RT</b> : ${rt}<br><b>Hashtags</b> : ${ht}<br><b>URLs</b> : ${urls}</p></div>`;
  }).join("") || "<p class='cap'>Aucun acteur.</p>";

  function tbl(rows, wKey="w"){
    const mx=Math.max(...(rows||[]).map(r=>r[wKey]!=null?r[wKey]:r.w),1e-9);
    return `<table><thead><tr><th>Entité</th><th></th><th>poids</th></tr></thead><tbody>${
      (rows||[]).map(r=>{
        const wv=r[wKey]!=null?r[wKey]:r.w;
        const raw=r.label||r.id;
        const lab=entityLink(looksLikeWeb(r.id)?(r.id||raw):raw);
        return `<tr><td>${lab}</td><td><div class="barwrap"><div class="bar" style="width:${100*wv/mx}%"></div></div></td><td>${Number(wv).toFixed(3)}</td></tr>`;
      }).join("")
    }</tbody></table>`;
  }
  document.getElementById("midsAgg").innerHTML =
    `<h4>${agg.mid_kind||"objets"}</h4>${tbl(agg.top_mids||[], "w_sum")}` +
    (agg.top_mids2&&agg.top_mids2.length?`<h4>${agg.mid2_kind||"MID₂"}</h4>${tbl(agg.top_mids2,"w_sum")}`:"");

  const traces = (m.components||[]).map((c,i)=>({
    type:"scatter", mode:"lines+markers", name:"C"+c.id,
    x:(c.time||[]).map(d=>d.day), y:(c.time||[]).map(d=>d.w),
    line:{color:COLORS[i%COLORS.length], width:2}
  }));
  Plotly.newPlot("timePlot", traces, {
    margin:{t:10,r:10,b:50,l:40}, paper_bgcolor:"#fff", xaxis:{tickangle:-35},
    legend:{orientation:"h", y:1.1}
  }, {responsive:true, displayModeBar:false});

  const pts = m.pca?.points||[];
  const maxMass = Math.max(...pts.map(p=>p.mass),1e-9);
  const pcaT=[];
  for (let r=1;r<=m.rank;r++){
    const sub=pts.filter(p=>p.dom===r);
    pcaT.push({type:"scattergl",mode:"markers",name:"C"+r,
      x:sub.map(p=>p.x),y:sub.map(p=>p.y),text:sub.map(p=>"@"+p.sn),
      marker:{color:COLORS[(r-1)%COLORS.length], size:sub.map(p=>5+12*Math.sqrt(p.mass/maxMass)), opacity:.75}});
  }
  Plotly.newPlot("pcaPlot", pcaT, {margin:{t:10,r:10,b:40,l:40}, paper_bgcolor:"#fff",
    legend:{orientation:"h", y:1.08}}, {responsive:true, displayModeBar:false});

  const h=m.heatmap||{z:[],user_labels:[]};
  Plotly.newPlot("heatPlot", [{type:"heatmap", z:h.z, y:h.user_labels,
    x:Array.from({length:m.rank},(_,i)=>"C"+(i+1)),
    colorscale:[[0,"#f7fafb"],[0.5,"#7eb8b4"],[1,"#0f6e6a"]]}],
    {margin:{t:10,r:20,b:40,l:110}, paper_bgcolor:"#fff", yaxis:{autorange:"reversed", tickfont:{size:9}}},
    {responsive:true, displayModeBar:false});

  Plotly.newPlot("giniPlot", [
    {type:"bar", name:"users", x:m.components.map(c=>"C"+c.id), y:m.components.map(c=>c.metrics?.gini_users??0), marker:{color:COLORS[0]}},
    {type:"bar", name:"mid", x:m.components.map(c=>"C"+c.id), y:m.components.map(c=>c.metrics?.gini_mid??0), marker:{color:COLORS[1]}},
  ], {barmode:"group", margin:{t:10,r:10,b:30,l:40}, paper_bgcolor:"#fff", yaxis:{range:[0,1]},
    legend:{orientation:"h", y:1.15}}, {responsive:true, displayModeBar:false});

  function hbar(elId, rows, color){
    const el = document.getElementById(elId);
    if (!el) return;
    const slice = (rows||[]).slice(0,20);
    const vals = slice.map(r => Number(r.w)||0);
    const maxV = Math.max(...vals, 1e-9);
    const anyClick = slice.some(r => xHandle(r.label||r.id) || looksLikeWeb(r.label||r.id) || looksLikeWeb(r.id));
    if (anyClick) {
      el.style.height = "auto";
      el.innerHTML = `<div class="hbar-html">${slice.map(r => {
        const lab = r.label || r.id;
        const wv = Number(r.w)||0;
        const pct = Math.round(100 * wv / maxV);
        const name = entityLink(looksLikeWeb(r.id) && !xHandle(lab) ? (r.id || lab) : lab);
        return `<div class="row">
          <div>${name}</div>
          <div class="bartrack"><div class="barfill" style="width:${pct}%;background:${color||"var(--accent)"}"></div></div>
          <div class="w">${wv.toFixed(3)}</div>
        </div>`;
      }).join("")}</div>`;
      return;
    }
    const labels = slice.map(r => r.label||r.id).reverse();
    const yvals = vals.slice().reverse();
    Plotly.newPlot(elId, [{type:"bar",orientation:"h",y:labels,x:yvals,marker:{color},
      hovertemplate:"%{y}<br>poids %{x:.4f}<extra></extra>"}],
      {margin:{t:8,r:16,b:36,l:120},paper_bgcolor:"#fff",xaxis:{title:"poids CP",rangemode:"tozero"},
       yaxis:{tickfont:{size:11}},height:Math.max(320,28*labels.length+60)},
      {responsive:true,displayModeBar:false});
  }

  const tabs = document.getElementById("compTabs");
  const compsRoot = document.getElementById("comps");
  tabs.innerHTML = m.components.map((c,i)=>{
    const pct = (c.signal_pct ?? c.metrics?.signal_pct);
    const pctLab = (pct!=null && !Number.isNaN(Number(pct)))
      ? ` <span class="pct">${Math.round(Number(pct)*10)/10}%</span>` : "";
    return `<button type="button" class="subtab${i===0?" on":""}" data-c="${c.id}">C${c.id}${pctLab}</button>`;
  }).join("");
  compsRoot.innerHTML = m.components.map((c,i)=>{
    const col = COLORS[i%COLORS.length];
    const met = c.metrics||{};
    const midLab = m.mid_label||"Objets";
    const topA = (c.users||[]).filter(u=>!u.below_magnitude).slice(0,5).map((x,j)=>`<li><span class="rk">${j+1}</span>${xLink(x.label)}<span class="w">${Number(x.w||0).toFixed(3)}</span></li>`).join("")||"<li>—</li>";
    const topM = (c.mid||[]).slice(0,5).map((x,j)=>`<li><span class="rk">${j+1}</span>${entityLink(x.label)}<span class="w">${Number(x.w||0).toFixed(3)}</span></li>`).join("")||"<li>—</li>";
    const pct = (c.signal_pct ?? met.signal_pct);
    const pctChip = (pct!=null && !Number.isNaN(Number(pct)))
      ? `<span class="comp-signal">${Math.round(Number(pct)*10)/10}% du signal</span>` : "";
    const weak = c.weak_signal || (pct!=null && Number(pct) < 1);
    return `<div class="subpanel" data-c="${c.id}" ${i? "hidden":""}>
      <div class="comp-brief">
        ${weak?`<div class="comp-weak-banner">Rang faible (&lt;1&nbsp;% du signal Kruskal) — à lire avec prudence (bruit / résidu).</div>`:""}
        ${renderLectureCard(c, m)}
        <div class="comp-brief-kpis">
          <span class="chip" style="background:${col};color:#fff">C${c.id}</span>
          ${pctChip}
          ${c.label?`<span class="chip">${esc(c.label)}</span>`:""}
          <span class="chip">Pic <b>${esc(met.peak||"—")}</b></span>
          <span class="chip">Gini users <b>${met.gini_users??"—"}</b></span>
          <span class="chip">Gini mid <b>${met.gini_mid??"—"}</b></span>
        </div>
        <div class="comp-brief-cols">
          <div><h5>Top acteurs</h5><ol>${topA}</ol></div>
          <div><h5>Top ${esc(midLab)}</h5><ol>${topM}</ol></div>
        </div>
      </div>
      <div class="comp-graphs who-first">
        <div><h4>Acteurs</h4><div id="cusers-c${c.id}" class="plot tall"></div></div>
        <div><h4>${esc(midLab)}</h4><div id="cmid-c${c.id}" class="plot tall"></div></div>
        ${c.mid2&&c.mid2.length?`<div><h4>${esc(m.mid2_label||"MID₂")}</h4><div id="cmid2-c${c.id}" class="plot tall"></div></div>`:""}
        <div class="plot-time"><h4>Temps</h4><div id="ctime-c${c.id}" class="plot"></div></div>
      </div>
      <div id="cbeh-c${c.id}"></div>
      <details class="comp-fold" open>
        <summary>Signature · réseau · table <span class="hint">détails</span></summary>
        <div class="fold-body">
          <div class="sig-block">
            <h4>Signature spatio-temporelle</h4>
            <div id="csig-c${c.id}" class="plot sig-plot"></div>
          </div>
          <div class="net-pair${(m.coupled && (c.network2 || c.mid2)) ? " dual" : ""}">
            <div class="net-pane">
              <h5>${esc((c.network&&c.network.mode_label) || m.mid_label || "Bras 1")}</h5>
              <div class="net-legend" id="cnetleg-c${c.id}"></div>
              <div id="cnet-c${c.id}" class="plot net-plot"></div>
            </div>
            ${(m.coupled && (c.network2 || c.mid2)) ? `<div class="net-pane">
              <h5>${esc((c.network2&&c.network2.mode_label) || m.mid2_label || "Bras 2")}</h5>
              <div class="net-legend" id="cnet2leg-c${c.id}"></div>
              <div id="cnet2-c${c.id}" class="plot net-plot"></div>
            </div>` : ""}
          </div>
          <div class="actor-metrics-wrap" id="cactors-c${c.id}"></div>
          <h4 style="margin:16px 0 6px;font-size:13px">Publications liées</h4>
          <div class="pubs-panel" id="cpubs-c${c.id}"></div>
        </div>
      </details>
    </div>`;
  }).join("");

  function forceLayout(nodes, edges, W, H, iters){
    const n=nodes.length; if(!n) return {};
    const pos={}, R=Math.min(W,H)*0.38;
    nodes.forEach((nd,i)=>{ const a=(2*Math.PI*i)/n-Math.PI/2; pos[nd.id]={x:W/2+R*Math.cos(a),y:H/2+R*Math.sin(a)}; });
    const k=Math.sqrt((W*H)/Math.max(n,1));
    for(let it=0;it<(iters||90);it++){
      const disp={}; nodes.forEach(nd=>disp[nd.id]={x:0,y:0});
      for(let i=0;i<n;i++) for(let j=i+1;j<n;j++){
        const a=nodes[i],b=nodes[j]; let dx=pos[a.id].x-pos[b.id].x, dy=pos[a.id].y-pos[b.id].y;
        let dist=Math.sqrt(dx*dx+dy*dy)||0.01; const f=(k*k)/dist; dx=dx/dist*f; dy=dy/dist*f;
        disp[a.id].x+=dx; disp[a.id].y+=dy; disp[b.id].x-=dx; disp[b.id].y-=dy;
      }
      (edges||[]).forEach(e=>{
        if(!pos[e.source]||!pos[e.target]) return;
        let dx=pos[e.target].x-pos[e.source].x, dy=pos[e.target].y-pos[e.source].y;
        let dist=Math.sqrt(dx*dx+dy*dy)||0.01; const ew=(e.n_shared!=null?e.n_shared:e.weight)||1; const f=(dist*dist)/k*0.08*Math.min(3,Math.sqrt(ew));
        dx=dx/dist*f; dy=dy/dist*f; disp[e.source].x+=dx; disp[e.source].y+=dy; disp[e.target].x-=dx; disp[e.target].y-=dy;
      });
      const cool=0.85*(1-it/(iters||90));
      nodes.forEach(nd=>{ let dx=disp[nd.id].x,dy=disp[nd.id].y; const d=Math.sqrt(dx*dx+dy*dy)||1;
        pos[nd.id].x+=(dx/d)*Math.min(d,8*cool); pos[nd.id].y+=(dy/d)*Math.min(d,8*cool);
        pos[nd.id].x=Math.max(28,Math.min(W-28,pos[nd.id].x)); pos[nd.id].y=Math.max(28,Math.min(H-28,pos[nd.id].y));
      });
    }
    return pos;
  }
  function nodeSizeByDegree(deg, maxDeg){
    const d=Number(deg)||0, m=Math.max(maxDeg||1,1);
    return 8+28*Math.sqrt(d/m);
  }
  function noverlapPixels(nodes, pos, sizeFn, iters){
    const ids=nodes.map(n=>n.id); const r={};
    ids.forEach(id=>{ r[id]=0.55*sizeFn(id)+10; });
    for(let it=0; it<(iters||90); it++){
      let moved=false;
      for(let i=0;i<ids.length;i++) for(let j=i+1;j<ids.length;j++){
        const a=ids[i], b=ids[j];
        let dx=pos[a].x-pos[b].x, dy=pos[a].y-pos[b].y, dist=Math.hypot(dx,dy);
        const minD=r[a]+r[b]; if(dist>=minD) continue;
        if(dist<1e-6){ const ang=((i*17+j*31)%360)*Math.PI/180; dx=Math.cos(ang); dy=Math.sin(ang); dist=1e-6; }
        const push=0.5*(minD-dist), ux=dx/dist, uy=dy/dist;
        pos[a].x+=ux*push; pos[a].y+=uy*push; pos[b].x-=ux*push; pos[b].y-=uy*push; moved=true;
      }
      if(!moved) break;
    }
    return pos;
  }
  function paintNetwork(elId, network, color, theme){
    const el=document.getElementById(elId); if(!el) return;
    const net=network||{}, nodes=net.nodes||[], edges=net.edges||[];
    if(!nodes.length){ el.innerHTML="<p class='cap' style='padding:16px'>Aucun acteur.</p>"; return; }
    const pal = theme==="arm2"
      ? {node:[[0,"#d7e0ea"],[0.4,"#3d5a80"],[0.72,"#7b4b94"],[1,"#9b2226"]],
         edge:[[0,"#c5d4e0"],[0.35,"#4a6fa5"],[0.65,"#8e5ea8"],[1,"#ae3b4a"]],
         tip:"#1c2a3a", tipBorder:"#3d5a80", paper:"#f6f8fb", ink:"#1c2a3a", strong:"#7b4b94"}
      : {node:[[0,"#d5e8e4"],[0.4,"#1a7a72"],[0.72,"#c47a1a"],[1,"#9a3412"]],
         edge:[[0,"#c9ddd8"],[0.35,"#2a8f86"],[0.65,"#d0892a"],[1,"#b45309"]],
         tip:"#14323f", tipBorder:"#1a7a72", paper:"#f7faf9", ink:"#14323f", strong:"#c47a1a"};
    const W=Math.max(560,el.clientWidth||720), H=520;
    const maxDeg=Math.max(...nodes.map(n=>Number(n.degree)||0),1);
    let pos={};
    if(String(net.layout||"").startsWith("pca") || nodes.some(n=>n.x!=null)){
      const xs=nodes.map(n=>Number(n.x)||0), ys=nodes.map(n=>Number(n.y)||0);
      const minX=Math.min(...xs), maxX=Math.max(...xs), minY=Math.min(...ys), maxY=Math.max(...ys);
      const sx=(maxX-minX)||1, sy=(maxY-minY)||1, pad=78;
      nodes.forEach(n=>{
        const nx=((Number(n.x)||0)-minX)/sx, ny=((Number(n.y)||0)-minY)/sy;
        pos[n.id]={x:pad+Math.pow(nx,0.92)*(W-2*pad), y:pad+Math.pow(ny,0.92)*(H-2*pad)};
      });
    } else pos=forceLayout(nodes,edges,W,H,140);
    const sizeOf=id=>{ const n=nodes.find(x=>x.id===id); return nodeSizeByDegree(n&&n.degree,maxDeg); };
    pos=noverlapPixels(nodes,pos,sizeOf,120);
    nodes.forEach(n=>{ pos[n.id].x=Math.max(44,Math.min(W-44,pos[n.id].x)); pos[n.id].y=Math.max(44,Math.min(H-44,pos[n.id].y)); });
    const modeLab=net.mode_label||"lien tenseur", edgeFr=net.edge_fr||"objets partagés";
    function nShared(e){ return e.n_shared!=null?Number(e.n_shared)||0:(e.shared||e.shared_targets||[]).length; }
    const shareCounts=edges.map(nShared), maxShare=Math.max(...shareCounts,1);
    const maxWcp=Math.max(...nodes.map(n=>Number(n.w)||0),1e-9);
    const CP_SCALE=pal.node, EDGE_SCALE=pal.edge;
    function lerpColor(t){
      const x=Math.max(0,Math.min(1,t)); let a=EDGE_SCALE[0], b=EDGE_SCALE[EDGE_SCALE.length-1];
      for(let i=0;i<EDGE_SCALE.length-1;i++) if(x>=EDGE_SCALE[i][0]&&x<=EDGE_SCALE[i+1][0]){ a=EDGE_SCALE[i]; b=EDGE_SCALE[i+1]; break; }
      const u=(x-a[0])/((b[0]-a[0])||1);
      const pa=a[1], pb=b[1];
      const ra=parseInt(pa.slice(1,3),16),ga=parseInt(pa.slice(3,5),16),ba=parseInt(pa.slice(5,7),16);
      const rb=parseInt(pb.slice(1,3),16),gb=parseInt(pb.slice(3,5),16),bb=parseInt(pb.slice(5,7),16);
      return `rgb(${Math.round(ra+(rb-ra)*u)},${Math.round(ga+(gb-ga)*u)},${Math.round(ba+(bb-ba)*u)})`;
    }
    function edgeWidth(ns){ return 0.9+5.5*Math.sqrt((Number(ns)||0)/maxShare); }
    function edgeHoverHtml(e){
      const shared=e.shared||e.shared_targets||[]; const ns=nShared(e);
      const head=`<b>${esc(e.source_label||"")} — ${esc(e.target_label||"")}</b>`;
      if(e.kind==="rt") return `${head}<br>${esc(modeLab)} · poids <b>${e.weight}</b>`;
      const lines=[head, `${esc(modeLab)} · <b>${ns}</b> ${esc(edgeFr)}` +
        ` <span style="opacity:.75">(couleur/épaisseur = n distincts)</span>`,
        `<span style="opacity:.8">Objets MID Ck partagés :</span>`];
      if(!shared.length) lines.push("· (aucun détail)"); else shared.forEach(t=>lines.push("· "+esc(t)));
      if(ns>shared.length) lines.push(`· … +${ns-shared.length} autres`);
      return lines.join("<br>");
    }
    const edgeMeta=[];
    const traces=[];
    [[0,0.25,"Peu d’éléments partagés"],[0.25,0.5,"Partage moyen"],[0.5,0.75,"Beaucoup d’éléments"],[0.75,1.01,"Partage dominant"]].forEach((st,si)=>{
      const xs=[],ys=[]; let widthSum=0,nIn=0;
      edges.forEach((e,ei)=>{ const rel=shareCounts[ei]/maxShare; if(rel<st[0]||rel>=st[1]) return;
        const a=pos[e.source],b=pos[e.target]; if(!a||!b) return;
        xs.push(a.x,b.x,null); ys.push(a.y,b.y,null);
        widthSum+=edgeWidth(shareCounts[ei]); nIn++;
        edgeMeta.push({a,b,html:edgeHoverHtml(e),ns:shareCounts[ei]});
      });
      if(!xs.length) return;
      traces.push({type:"scatter",mode:"lines",name:st[2],x:xs,y:ys,hoverinfo:"skip",
        line:{color:lerpColor((st[0]+Math.min(st[1],1))/2),width:widthSum/Math.max(nIn,1)},opacity:0.4+0.15*si});
    });
    function bindEdgeHover(gd){
      if(!gd||!edgeMeta.length) return;
      let tip=gd.querySelector(".net-edge-tip");
      if(!tip){
        tip=document.createElement("div"); tip.className="net-edge-tip"; tip.setAttribute("role","tooltip");
        Object.assign(tip.style,{position:"absolute",display:"none",zIndex:"40",pointerEvents:"none",maxWidth:"360px",
          padding:"8px 11px",borderRadius:"8px",background:pal.tip,color:"#f4faf9",fontSize:"12px",lineHeight:"1.4",
          boxShadow:"0 8px 22px rgba(20,40,50,.22)",border:"1px solid "+pal.tipBorder});
        gd.style.position="relative"; gd.appendChild(tip);
      }
      const toPix=(x,y)=>{ try{ const xa=gd._fullLayout.xaxis,ya=gd._fullLayout.yaxis; return {x:xa._offset+xa.l2p(x),y:ya._offset+ya.l2p(y)}; }catch(e){ return {x,y}; } };
      const distSeg=(px,py,ax,ay,bx,by)=>{ const dx=bx-ax,dy=by-ay,L=dx*dx+dy*dy||1; let t=((px-ax)*dx+(py-ay)*dy)/L; t=Math.max(0,Math.min(1,t)); return Math.hypot(px-(ax+t*dx),py-(ay+t*dy)); };
      const onMove=ev=>{
        const rect=gd.getBoundingClientRect(); const px=ev.clientX-rect.left, py=ev.clientY-rect.top;
        for(const n of nodes){ const P=toPix(pos[n.id].x,pos[n.id].y); const r=0.55*nodeSizeByDegree(n.degree,maxDeg)+6;
          if(Math.hypot(px-P.x,py-P.y)<=r){ tip.style.display="none"; return; } }
        let best=null,bestD=Infinity;
        edgeMeta.forEach(ed=>{ const A=toPix(ed.a.x,ed.a.y),B=toPix(ed.b.x,ed.b.y); const d=distSeg(px,py,A.x,A.y,B.x,B.y);
          const tol=12+0.7*edgeWidth(ed.ns); if(d<=tol&&d<bestD){ bestD=d; best=ed; } });
        if(!best){ tip.style.display="none"; return; }
        tip.innerHTML=best.html; tip.style.display="block";
        const tw=tip.offsetWidth||200, th=tip.offsetHeight||60;
        let left=px+14, top=py-th-10; if(left+tw>rect.width-8) left=px-tw-10; if(top<4) top=py+14;
        tip.style.left=Math.max(4,left)+"px"; tip.style.top=Math.max(4,top)+"px";
      };
      const hide=()=>{ tip.style.display="none"; };
      gd.removeEventListener("mousemove",gd._netEdgeMove); gd.removeEventListener("mouseleave",gd._netEdgeLeave);
      gd._netEdgeMove=onMove; gd._netEdgeLeave=hide; gd.addEventListener("mousemove",onMove); gd.addEventListener("mouseleave",hide);
    }
    const degThresh=Math.max(2,Math.ceil(0.35*maxDeg)), wThresh=0.55*maxWcp;
    const mk=(subset,name,fade)=>({type:"scatter",mode:"markers+text",name,
      x:subset.map(n=>pos[n.id].x),y:subset.map(n=>pos[n.id].y),
      text:subset.map(n=>((Number(n.degree)||0)>=degThresh||(Number(n.w)||0)>=wThresh)?n.label:""),
      textposition:"top center",textfont:{size:10,color:pal.ink,family:"Georgia, serif"},cliponaxis:false,
      customdata:subset.map(n=>({label:n.label,w:n.w,degree:n.degree,n_tweets:n.n_tweets,share_rt:n.share_rt})),
      marker:{size:subset.map(n=>nodeSizeByDegree(n.degree,maxDeg)),
        color:subset.map(n=>Number(n.w)||0),colorscale:CP_SCALE,cmin:0,cmax:maxWcp,opacity:fade,
        line:{width:subset.map(n=>(Number(n.w)||0)>=wThresh?2.2:1.0),color:subset.map(n=>(Number(n.w)||0)>=wThresh?pal.strong:"#ffffff")},
        colorbar:name==="Acteurs (poids CP)"?{title:{text:"poids CP",font:{size:11}},thickness:11,len:0.42,y:0.32,tickfont:{size:10}}:undefined,
        showscale:name==="Acteurs (poids CP)"},
      hovertemplate:"<b>%{customdata.label}</b><br>poids CP <b>%{customdata.w:.3f}</b><br>degré <b>%{customdata.degree}</b><extra></extra>"});
    traces.push(mk(nodes.filter(n=>!n.isolated),"Acteurs (poids CP)",.94));
    const isol=nodes.filter(n=>n.isolated); if(isol.length) traces.push(mk(isol,"Sans lien",.38));
    Plotly.newPlot(elId,traces,{margin:{t:40,r:68,b:18,l:18},paper_bgcolor:pal.paper,plot_bgcolor:pal.paper,
      title:{text:modeLab+" · liens ∝ objets partagés · nœuds = poids CP",font:{size:11,color:"#5a6570"}},
      xaxis:{visible:false,zeroline:false,showgrid:false,scaleanchor:"y",scaleratio:1,range:[-8,W+8]},
      yaxis:{visible:false,zeroline:false,showgrid:false,range:[-8,H+8]},
      legend:{orientation:"h",y:1.14,font:{size:10}},hovermode:"closest",dragmode:"pan"},
      {responsive:true,displayModeBar:true,displaylogo:false,modeBarButtonsToInclude:["pan2d","zoom2d","autoScale2d","resetScale2d"],scrollZoom:true}).then(()=>{
      el.style.cursor="grab"; bindEdgeHover(el);
      el.on("plotly_click",ev=>{ const pt=ev?.points?.[0]; const cd=pt?.customdata; openX((cd&&(cd.label||cd))||pt?.text||""); });
    });
    let chips=el.parentElement&&el.parentElement.querySelector(".x-chips-net");
    if(!chips&&el.parentElement){ chips=document.createElement("div"); chips.className="x-chips x-chips-net"; el.insertAdjacentElement("afterend", chips); }
    if(chips){ const byDeg=nodes.slice().sort((a,b)=>(b.degree||0)-(a.degree||0)); chips.innerHTML=byDeg.slice(0,24).map(n=>xLink(n.label)).join(""); }
  }

  function fmtTop(rows, hash=false, web=false){
    const slice=(rows||[]).slice(0,5);
    if (!slice.length) return "—";
    return `<ul class="toplist">${slice.map(x=>{
      let lab;
      if (hash) lab = "#"+esc(x.label);
      else if (web || looksLikeWeb(x.id||x.label)) lab = webLink(x.id||x.label);
      else lab = entityLink(x.label);
      return `<li>${lab} <span class="cap">(${x.n})</span></li>`;
    }).join("")}</ul>`;
  }
  function fmtTopList(rows, opts={}){
    const slice=(rows||[]).slice(0, opts.n||10);
    if (!slice.length) return "<li class='cap'>—</li>";
    return slice.map(x=>{
      let lab;
      if (opts.hash) lab="#"+esc(x.label);
      else if (opts.web || looksLikeWeb(x.id||x.label)) lab=webLink(x.id||x.label);
      else lab=entityLink(x.label);
      return `<li>${lab} <span class="cap">(${x.n})</span></li>`;
    }).join("");
  }
  function behaviorTopsPanel(bt){
    if (!bt) return "<p class='cap'>Pas de tops comportementaux.</p>";
    const thr = bt.magnitude_threshold != null ? Number(bt.magnitude_threshold).toPrecision(3) : "—";
    const w1 = bt.w_top != null ? Number(bt.w_top).toFixed(3) : "—";
    return `<div class="behavior-tops">
      <p class="meta"><b>${bt.n_actors||0}</b> acteur(s) · w₁=${w1} · seuil w≥${thr}</p>
      <div class="col"><h5>Top cibles RT</h5><ul>${fmtTopList(bt.top_rt_targets)}</ul></div>
      <div class="col"><h5>Top mentions</h5><ul>${fmtTopList(bt.top_mentions)}</ul></div>
      <div class="col"><h5>Top hashtags</h5><ul>${fmtTopList(bt.top_hashtags,{hash:true})}</ul></div>
      <div class="col"><h5>Top URLs</h5><ul>${fmtTopList(bt.top_urls,{web:true})}</ul></div>
    </div>`;
  }
  const FR_MONTHS = ["jan","fév","mars","avr","mai","juin","juil","août","sept","oct","nov","déc"];
  function frTimeLabel(s){
    const str=String(s||"");
    const m=str.match(/^(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2}))?/);
    if(!m) return str.length>18?str.slice(0,16):str;
    const day=`${parseInt(m[3],10)} ${FR_MONTHS[parseInt(m[2],10)-1]}`;
    return m[4]?`${day} ${m[4]}:${m[5]}`:day;
  }
  function paintSpatioSignature(elId, c, midLabel, color){
    const el=document.getElementById(elId); if(!el) return;
    let times=(c.time||[]).slice();
    if(!times.length){ el.innerHTML="<p class='cap' style='padding:16px'>Pas de série temporelle.</p>"; return; }
    if(times.length>90) times=times.slice().sort((a,b)=>(b.w||0)-(a.w||0)).slice(0,90).sort((a,b)=>String(a.day).localeCompare(String(b.day)));
    const actors=(c.users||[]).slice().sort((a,b)=>(b.w||0)-(a.w||0)).slice(0,14);
    const mids=(c.mid||[]).slice().sort((a,b)=>(b.w||0)-(a.w||0)).slice(0,10);
    if(!actors.length||!mids.length){ el.innerHTML="<p class='cap' style='padding:16px'>Acteurs ou objets insuffisants.</p>"; return; }
    const xLab=times.map(d=>frTimeLabel(d.day));
    const tw=times.map(d=>Number(d.w)||0);
    const twMax=Math.max(...tw,1e-12);
    const twN=tw.map(v=>v/twMax);
    const zA=actors.map(u=>tw.map(t=>(Number(u.w)||0)*t));
    const zM=mids.map(o=>tw.map(t=>(Number(o.w)||0)*t));
    const maxA=Math.max(...zA.flat(),1e-12), maxM=Math.max(...zM.flat(),1e-12);
    const zAn=zA.map(r=>r.map(v=>v/maxA)), zMn=zM.map(r=>r.map(v=>v/maxM));
    const peakIdx=tw.reduce((b,v,i)=>v>tw[b]?i:b,0);
    const actorLabs=actors.map(u=>u.label||u.id);
    const midLabs=mids.map(o=>{ const lab=o.label||o.id||""; return String(lab).length>28?String(lab).slice(0,26)+"…":lab; });
    const midTitle=String(midLabel||"Objets").toUpperCase();
    const greenScale=[[0,"#f3f5f2"],[0.25,"#c5d4c0"],[0.5,"#7fa37a"],[0.75,"#3f6b45"],[1,"#1a3d28"]];
    const peakShape={type:"rect",xref:"x",yref:"paper",x0:peakIdx-0.45,x1:peakIdx+0.45,y0:0,y1:1,
      line:{color:"#5a6570",width:1,dash:"dot"},fillcolor:"rgba(90,101,112,0.07)"};
    el.style.height=Math.max(520,160+actorLabs.length*18+midLabs.length*18)+"px";
    Plotly.newPlot(elId,[
      {type:"bar",x:xLab,y:twN,marker:{color:color||"#2f6b4f"},hovertemplate:"%{x}<br>%{y:.2f}<extra>Temps</extra>",xaxis:"x",yaxis:"y"},
      {type:"heatmap",x:xLab,y:actorLabs,z:zAn,colorscale:greenScale,zmin:0,zmax:1,showscale:false,
        hovertemplate:"%{y}<br>%{x}<br>%{z:.2f}<extra></extra>",xaxis:"x",yaxis:"y2"},
      {type:"heatmap",x:xLab,y:midLabs,z:zMn,colorscale:greenScale,zmin:0,zmax:1,
        colorbar:{title:{text:"Faible → Fort",side:"right"},len:0.28,y:0.14,thickness:12,tickvals:[0,1],ticktext:["Faible","Fort"]},
        hovertemplate:"%{y}<br>%{x}<br>%{z:.2f}<extra></extra>",xaxis:"x",yaxis:"y3"}
    ],{
      margin:{t:28,r:70,b:48,l:110},paper_bgcolor:"#fbfcfd",plot_bgcolor:"#fbfcfd",showlegend:false,shapes:[peakShape],
      annotations:[
        {text:"TEMPS",xref:"paper",yref:"paper",x:0.01,y:0.98,showarrow:false,font:{size:10,color:"#5a6570"},xanchor:"left"},
        {text:"ACTEURS",xref:"paper",yref:"paper",x:0.01,y:0.68,showarrow:false,font:{size:10,color:"#5a6570"},xanchor:"left"},
        {text:esc(midTitle),xref:"paper",yref:"paper",x:0.01,y:0.30,showarrow:false,font:{size:10,color:"#5a6570"},xanchor:"left"},
        {text:"pic "+xLab[peakIdx],xref:"x",yref:"paper",x:peakIdx,y:1.02,showarrow:false,font:{size:10,color:"#5a6570"}}
      ],
      xaxis:{anchor:"y3",tickangle:-35,tickfont:{size:10},showgrid:false,zeroline:false,type:"category"},
      yaxis:{domain:[0.74,1],showticklabels:false,showgrid:false,zeroline:false,range:[0,1.05]},
      yaxis2:{domain:[0.38,0.70],autorange:"reversed",tickfont:{size:10},showgrid:false,zeroline:false},
      yaxis3:{domain:[0,0.32],autorange:"reversed",tickfont:{size:10},showgrid:false,zeroline:false}
    },{responsive:true,displayModeBar:false});
  }
  const TWITTER_EPOCH_MS = 1288834974657;
  function snowflakeCreatedAt(uid){
    try {
      const i = BigInt(String(uid||"").trim());
      if (i <= 0n || i < (1n << 49n)) return null;
      const ms = Number((i >> 22n) + BigInt(TWITTER_EPOCH_MS));
      const d = new Date(ms);
      if (Number.isNaN(d.getTime())) return null;
      const y = d.getUTCFullYear();
      if (y < 2006 || d.getTime() > Date.now()) return null;
      const pad = n => String(n).padStart(2,"0");
      return `${y}-${pad(d.getUTCMonth()+1)}-${pad(d.getUTCDate())} ${pad(d.getUTCHours())}:${pad(d.getUTCMinutes())}:${pad(d.getUTCSeconds())} UTC`;
    } catch(e) { return null; }
  }
  function accountCreatedLabel(u){
    if (u && u.account_created_at) return String(u.account_created_at);
    return snowflakeCreatedAt(u && (u.id || u.user_id)) || "—";
  }
  function actorMetricsTable(users, usersExcluded){
    const renderRow=(u,excl)=>{
      const ntw=u.n_tweets||0;
      const share=u.share_rt!=null?u.share_rt:(ntw?(u.n_rt||0)/ntw:0);
      const tag=excl?`<span class="excl-tag">exclu</span>`:"";
      return `<tr class="${excl?"actor-excl":""}">
        <td>${xLink(u.label)}${tag}<div class="cap">w=${Number(u.w||0).toFixed(3)}</div></td>
        <td class="num created-at">${esc(accountCreatedLabel(u))}</td>
        <td class="num">${fmt(ntw)}</td><td class="num">${Math.round(100*share)}%</td>
        <td class="num">${fmt(u.n_orig||0)}</td>
        <td><div class="bio" title="${esc(u.bio||"")}">${esc(u.bio||"—")}</div></td>
        <td>${excl?"—":fmtTop(u.top_rt_targets)}</td><td>${excl?"—":fmtTop(u.top_mentions)}</td>
        <td>${excl?"—":fmtTop(u.top_hashtags,true)}</td><td>${excl?"—":fmtTop(u.top_urls||u.top_domains,false,true)}</td></tr>`;
    };
    const retained=(users||[]).filter(u=>!u.below_magnitude);
    const excluded=(usersExcluded||[]).length?usersExcluded:(users||[]).filter(u=>u.below_magnitude);
    return `<table class="actor-metrics"><thead><tr>
      <th>Acteur</th><th>Création compte</th><th>Pubs</th><th>% RT</th><th>Propres</th><th>Bio</th>
      <th>Top 5 cibles RT</th><th>Top 5 mentions</th><th>Top 5 hashtags</th><th>Top 5 URLs</th>
    </tr></thead><tbody>${[...retained.map(u=>renderRow(u,false)),...excluded.map(u=>renderRow(u,true))].join("")}</tbody></table>`;
  }
  function pubTypeLabel(p){
    const t=String(p.tweet_type||"").toLowerCase();
    if (t==="retweet"||p.is_rt) return ["RT","rt"];
    if (t==="reply") return ["Reply","orig"];
    if (t==="quote") return ["Quote","orig"];
    return ["Original","orig"];
  }
  function renderPubsPanel(el,c){
    if(!el) return;
    const pubs=c.pubs||{}, actors=pubs.actors||[], objects=pubs.objects||[];
    if(!actors.length&&!objects.length){ el.innerHTML=`<p class="pubs-empty">Publications non attachées.</p>`; return; }
    const state={view:"actors",rt:"all",sort:"eng"};
    const paint=()=>{
      let rows=state.view==="objects"?objects.slice():actors.slice();
      if(state.rt==="orig") rows=rows.filter(p=>!p.is_rt&&String(p.tweet_type||"").toLowerCase()!=="retweet");
      if(state.rt==="rt") rows=rows.filter(p=>p.is_rt||String(p.tweet_type||"").toLowerCase()==="retweet");
      if(state.sort==="eng") rows.sort((a,b)=>(b.engagement||0)-(a.engagement||0));
      else if(state.sort==="date") rows.sort((a,b)=>String(b.created_at||"").localeCompare(String(a.created_at||"")));
      else rows.sort((a,b)=>(b.like_count||0)-(a.like_count||0));
      el.querySelector(".pubs-list").innerHTML = rows.length?rows.map(p=>{
        const [lab,cls]=pubTypeLabel(p);
        const matches=(p.matched_objects||[]).map(m=>`<span class="match">${esc(m)}</span>`).join("");
        const tags=(p.hashtags||[]).slice(0,5).map(t=>`#${esc(t)}`).join(" ");
        const urls=(p.urls||[]).slice(0,2).map(u=>webLink(u)).join(" · ");
        const link=p.x_url?`<a href="${esc(p.x_url)}" target="_blank" rel="noopener">ouvrir</a>`:"";
        return `<article class="pub-card"><div class="head">${xLink(p.label||p.screen_name)}
          <span class="type ${cls}">${lab}</span><span class="cap">${esc(p.created_at||"")}</span>
          <span class="eng">♥ ${fmt(p.like_count||0)} · RT ${fmt(p.retweet_count||0)} · 💬 ${fmt(p.reply_count||0)}</span>${link}</div>
          <p class="text">${esc(p.text||"")}</p>
          <div class="meta-row">${matches}${tags?`<span>${tags}</span>`:""}${urls?`<span>${urls}</span>`:""}</div></article>`;
      }).join(""):`<p class="pubs-empty">Aucune publication pour ce filtre.</p>`;
      el.querySelectorAll("[data-rt]").forEach(b=>b.classList.toggle("on",b.dataset.rt===state.rt));
      el.querySelectorAll("[data-view]").forEach(b=>b.classList.toggle("on",b.dataset.view===state.view));
    };
    el.innerHTML=`<div class="pubs-toolbar">
      <div class="seg"><button type="button" data-view="actors" class="on">Acteurs (${actors.length})</button>
        <button type="button" data-view="objects">Objets (${objects.length})</button></div>
      <div class="seg"><button type="button" data-rt="all" class="on">Tous</button>
        <button type="button" data-rt="orig">Hors RT</button>
        <button type="button" data-rt="rt">RT seuls</button></div>
      <select data-sort><option value="eng">Engagements</option><option value="date">Date</option><option value="likes">Likes</option></select>
    </div><div class="pubs-list"></div>`;
    el.querySelectorAll("[data-view]").forEach(b=>b.onclick=()=>{state.view=b.dataset.view;paint();});
    el.querySelectorAll("[data-rt]").forEach(b=>b.onclick=()=>{state.rt=b.dataset.rt;paint();});
    el.querySelector("[data-sort]").onchange=e=>{state.sort=e.target.value;paint();};
    paint();
  }

  m.components.forEach((c,i)=>{
    const col = COLORS[i%COLORS.length];
    const traces=[{type:"scatter",mode:"lines+markers",name:"C"+c.id,
      x:(c.time||[]).map(d=>d.day),y:(c.time||[]).map(d=>d.w),
      line:{color:col,width:2.5},marker:{size:6}}];
    if (c.time2) traces.push({type:"scatter",mode:"lines+markers",name:"couche 2",
      x:c.time2.map(d=>d.day),y:c.time2.map(d=>d.w),
      line:{color:col,width:1.8,dash:"dot"},marker:{size:5}});
    Plotly.newPlot("ctime-c"+c.id, traces, {
      margin:{t:10,r:10,b:50,l:44},paper_bgcolor:"#fff",
      xaxis:{tickangle:-35},yaxis:{title:"poids"},showlegend:traces.length>1
    }, {responsive:true,displayModeBar:false});
    hbar("cusers-c"+c.id, c.users, col);
    hbar("cmid-c"+c.id, c.mid, col);
    if (c.mid2&&c.mid2.length) hbar("cmid2-c"+c.id, c.mid2, COLORS[(i+1)%COLORS.length]);
    paintSpatioSignature("csig-c"+c.id, c, m.mid_label, col);
    const beh=document.getElementById("cbeh-c"+c.id);
    if (beh) beh.innerHTML = behaviorTopsPanel(c.behavior_tops);
    const box=document.getElementById("cactors-c"+c.id);
    if (box) box.innerHTML = actorMetricsTable(c.users, c.users_excluded);
    renderPubsPanel(document.getElementById("cpubs-c"+c.id), c);
    const net=c.network||{};
    const net2=c.network2||null;
    const leg=document.getElementById("cnetleg-c"+c.id);
    if (leg) leg.innerHTML=`<span><span class="sw" style="background:#1a7a72"></span>${esc(net.mode_label||"lien tenseur")}</span>
      <span class="cap">AF 2D · ${net.n_edges||0} liens · ${net.n_isolated||0} isolés / ${net.n_nodes||0}</span>`;
    paintNetwork("cnet-c"+c.id, net, col, "arm1");
    if (net2 && (net2.nodes||[]).length) {
      const leg2=document.getElementById("cnet2leg-c"+c.id);
      if (leg2) leg2.innerHTML=`<span><span class="sw" style="background:#3d5a80"></span>${esc(net2.mode_label||"lien bras 2")}</span>
        <span class="cap">AF 2D · ${net2.n_edges||0} liens · ${net2.n_isolated||0} isolés / ${net2.n_nodes||0}</span>`;
      paintNetwork("cnet2-c"+c.id, net2, col, "arm2");
    }
  });

  tabs.querySelectorAll(".subtab").forEach(btn => {
    btn.onclick = () => {
      tabs.querySelectorAll(".subtab").forEach(b=>b.classList.toggle("on", b===btn));
      compsRoot.querySelectorAll(".subpanel").forEach(p => {
        p.hidden = String(p.dataset.c) !== String(btn.dataset.c);
      });
      requestAnimationFrame(() => {
        ["ctime","cusers","cmid","cmid2"].forEach(prefix => {
          const el = document.getElementById(prefix+"-c"+btn.dataset.c);
          if (el) try { Plotly.Plots.resize(el); } catch(e) {}
        });
      });
    };
  });
}
</script>
</body>
</html>
"""


_MEDIA_SN = {
    "bfmtv", "franceinfo", "europe1", "le_parisien", "cnews", "lemondefr", "libe",
    "lefigaro", "aftp", "reuters", "afpfr", "rte", "meteofrance", "lachainemeteo",
    "sudradio", "lci", "tf1", "france2", "france3", "rmc", "rtlfrance", "huffpost",
    "mediapart", "humanitefr", "ouestfrance", "ladepeche", "actufr", "meteoexpress",
}


def lecture_composante(m: dict, c: dict) -> dict:
    """Lecture structurée d’une composante CP (payload) — limites d’interprétation explicites."""

    def _sn(u: dict) -> str:
        return str(u.get("label") or u.get("id") or "").lstrip("@").lower()

    def _role(u: dict) -> str:
        s = _sn(u)
        if s in _MEDIA_SN or s.startswith("actufr") or "meteo" in s:
            return "média / info-météo"
        share = u.get("share_rt")
        ntw = u.get("n_tweets") or 0
        if share is None:
            return ""
        if share >= 0.7:
            return "relais (fort % RT)"
        if share <= 0.15 and ntw >= 20:
            return "surtout original"
        if share <= 0.15:
            return "peu de RT"
        return "mixte"

    def _labs(rows, n=3) -> list[str]:
        out = []
        for r in (rows or [])[:n]:
            lab = str(r.get("label") or r.get("id") or "?").replace("\n", " ").strip()
            if len(lab) > 48:
                lab = lab[:45] + "…"
            out.append(lab)
        return out

    def _short_mid(lab) -> str:
        return str(lab or "objets").replace("(tenseur 1)", "").replace("(tenseur 2)", "").strip()

    cid = c.get("id")
    pct = c.get("signal_pct")
    met = c.get("metrics") or {}
    peak = met.get("peak") or "—"
    lag = met.get("lag_days")
    lag_u = met.get("lag_unit") or "j"
    gini_u = met.get("gini_users")
    gini_m = met.get("gini_mid")
    weak = bool(c.get("weak_signal") or (pct is not None and float(pct) < 1))
    relaxed = bool(met.get("magnitude_relaxed"))
    users = [u for u in (c.get("users") or []) if not u.get("below_magnitude")]
    mid = c.get("mid") or []
    mid2 = c.get("mid2") or []
    mid_lab = _short_mid(m.get("mid_label") or "objets")
    mid2_lab = _short_mid(m.get("mid2_label") or "bras 2")
    coupled = bool(m.get("coupled"))
    has_users = m.get("has_users", True)
    has_time = m.get("has_time", True)

    objs = _labs(mid, 3)
    objs2 = _labs(mid2, 3)

    # --- Quand ---
    if has_time:
        quand = f"Pic facteur temps : {peak}"
        if coupled and lag is not None:
            try:
                lf = float(lag)
            except Exception:
                lf = 0.0
            if lf <= -1:
                quand += f" · bras « {mid_lab} » en avance ≈ {abs(lf):.0f}{lag_u}"
            elif lf >= 1:
                quand += f" · bras « {mid2_lab} » en avance ≈ {lf:.0f}{lag_u}"
            else:
                quand += " · pics T₁/T₂ proches (pas = même instant pour chaque pub)"
        quand_detail = (
            "Le pic est celui du facteur temporel du rang (poids C), "
            "pas la preuve que chaque top user a agi ce jour-là sur chaque top objet."
        )
    else:
        quand = f"Sans temps d’activité (facteur C = {m.get('mode2_label') or 'mode 3'})"
        quand_detail = ""

    # --- Qui ---
    emetteurs = []
    hub = None
    if users:
        w0 = float(users[0].get("w") or 0)
        w1 = float(users[1].get("w") or 0) if len(users) > 1 else 0
        if len(users) == 1 or (gini_u is not None and gini_u >= 0.55) or (w1 > 0 and w0 >= 2.2 * w1):
            hub = users[0]
    for u in users[:4]:
        role = _role(u)
        emetteurs.append({
            "label": str(u.get("label") or u.get("id") or "?"),
            "role": role,
            "hub": hub is not None and u is hub,
            "w": round(float(u.get("w") or 0), 3),
        })
    if not has_users:
        qui_note = "Facteur A = mode non-émetteur."
    elif not users:
        qui_note = "Aucun émetteur retenu (filtre d’ordre de grandeur)."
    elif relaxed and len(users) <= 6:
        qui_note = "Noyau réduit (seuil assoupli)."
    elif hub is not None:
        qui_note = f"Régime dominé par {hub.get('label')} (forte concentration A)."
    else:
        qui_note = "Plusieurs émetteurs à fort poids A sur ce rang."

    # --- Objets ---
    mid1_block = {"label": mid_lab, "items": objs}
    mid2_block = {"label": mid2_lab, "items": objs2} if coupled and objs2 else None
    if gini_m is not None and gini_m >= 0.5:
        obj_note = "Profil objets concentré (Gini MID élevé)."
    elif gini_m is not None and gini_m <= 0.15 and len(objs) >= 3:
        obj_note = "Profil objets plutôt diffus."
    else:
        obj_note = ""

    # --- Implication / non-implication (précision méthodologique) ---
    if coupled:
        implique = (
            f"Rang CP couplé (USER partagé, MuLOT Map 0→0) : même profil d’émetteurs A "
            f"explique à la fois le bras « {mid_lab} » et le bras « {mid2_lab} ». "
            f"Les tops listés sont les variables à fort poids sur ce rang — co-activation "
            f"dans le modèle (produit externe λ·A·B·C / λ·A·D·E), pas un graphe d’arêtes."
        )
        nimplique = (
            "Cela n’implique pas que chaque compte top a utilisé chaque n-gramme et chaque URL "
            "aux mêmes dates, ni un lien social direct entre tous les tops. "
            "Chaque bras a son propre facteur objets (et son propre facteur temps T₁/T₂)."
        )
    else:
        implique = (
            "Rang CP simple : masse reconstruite là où émetteur × objet × temps "
            "ont tous un fort poids sur ce rang (produit externe)."
        )
        nimplique = (
            "Ce n’est pas « tous les tops users × tous les tops objets × toutes les dates du pic » "
            "en co-occurrences observées : seuls certains triplets existent dans le tenseur."
        )

    titre = f"C{cid}"
    if weak:
        titre += " · rang résiduel"
    precis = (
        f"{titre}"
        + (f" ({pct}% du signal)" if pct is not None else "")
        + f" — {quand}. "
        + (qui_note + " " if qui_note else "")
        + nimplique.split(".")[0] + "."
    )

    return {
        "titre": titre,
        "pct": pct,
        "weak": weak,
        "quand": quand,
        "quand_detail": quand_detail,
        "emetteurs": emetteurs,
        "qui_note": qui_note,
        "mid1": mid1_block,
        "mid2": mid2_block,
        "obj_note": obj_note,
        "implique": implique,
        "nimplique": nimplique,
        "precis": precis.replace("  ", " ").strip(),
        "coupled": coupled,
    }


def phrase_analyse_composante(m: dict, c: dict) -> str:
    """Compat : résumé textuel (précis) de la lecture structurée."""
    return lecture_composante(m, c).get("precis") or ""


def inject_phrases_analyse(data: dict) -> bool:
    """Attache `lecture` (structurée) + `phrase_analyse` (précis) à chaque composante."""
    changed = False
    for m in data.get("modalities") or []:
        for c in m.get("components") or []:
            lec = lecture_composante(m, c)
            ph = lec.get("precis") or ""
            if c.get("lecture") != lec:
                c["lecture"] = lec
                changed = True
            if c.get("phrase_analyse") != ph:
                c["phrase_analyse"] = ph
                changed = True
    return changed


def inject_signal_pct(data: dict) -> bool:
    """Injecte signal_pct sur chaque composante si absent (proxy masse acteurs×objets).

    Quand les λ Kruskal MuLOT sont présents dans stats.lambdas, on les utilise.
    Sinon : Σ|w_users| × Σ|w_mid| par rang, normalisé en %.
    """
    changed = False
    for m in data.get("modalities") or []:
        comps = m.get("components") or []
        if not comps:
            continue
        stats = m.setdefault("stats", {})
        lambs = stats.get("lambdas")
        if lambs and len(lambs) >= len(comps):
            tot = sum(abs(float(x)) for x in lambs[: len(comps)]) or 1.0
            pcts = [round(100.0 * abs(float(lambs[i])) / tot, 2) for i in range(len(comps))]
        else:
            masses = []
            for c in comps:
                su = sum(abs(float(u.get("w") or 0)) for u in (c.get("users") or []))
                sm = sum(abs(float(x.get("w") or 0)) for x in (c.get("mid") or []))
                masses.append(max(su, 1e-12) * max(sm, 1e-12))
            tot = sum(masses) or 1.0
            pcts = [round(100.0 * x / tot, 2) for x in masses]
            stats["signal_pct_source"] = "proxy_mass_users_mid"
        stats["signal_pct"] = pcts
        for i, c in enumerate(comps):
            if c.get("signal_pct") == pcts[i] and (c.get("metrics") or {}).get("signal_pct") == pcts[i]:
                continue
            c["signal_pct"] = pcts[i]
            met = c.setdefault("metrics", {})
            met["signal_pct"] = pcts[i]
            changed = True
    return changed


def write_reports(out_dir: Path, hour_dir: Path | None = None) -> list[Path]:
    payload_path = out_dir / "payload.json"
    if not payload_path.is_file():
        raise SystemExit(f"payload.json introuvable dans {out_dir}")
    data = json.loads(payload_path.read_text(encoding="utf-8"))
    changed_day = inject_signal_pct(data) | inject_phrases_analyse(data)
    if changed_day:
        payload_path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    hour_data = None
    if hour_dir is not None:
        hp = hour_dir.resolve() / "payload.json"
        if not hp.is_file():
            raise SystemExit(f"payload.json horaire introuvable dans {hour_dir}")
        hour_data = json.loads(hp.read_text(encoding="utf-8"))
        changed_h = inject_signal_pct(hour_data) | inject_phrases_analyse(hour_data)
        if changed_h:
            hp.write_text(json.dumps(hour_data, ensure_ascii=False), encoding="utf-8")

    js = out_dir / "data.js"
    # Préserver HEAT_CP_HOUR déjà présent dans data.js si pas de --hour-out
    hour_blob = ""
    if hour_data is None and js.is_file():
        txt = js.read_text(encoding="utf-8")
        if "window.HEAT_CP_HOUR" in txt:
            hour_blob = "\n" + txt[txt.index("window.HEAT_CP_HOUR") :]
            # Réinjecter % signal + phrases dans le blob horaire si possible
            try:
                hour_json = txt[txt.index("window.HEAT_CP_HOUR") :].split("=", 1)[1].strip()
                if hour_json.endswith(";"):
                    hour_json = hour_json[:-1]
                hd = json.loads(hour_json)
                if inject_signal_pct(hd) | inject_phrases_analyse(hd):
                    hour_blob = "\nwindow.HEAT_CP_HOUR = " + json.dumps(hd, ensure_ascii=False) + ";"
            except Exception:
                pass
    parts = ["window.HEAT_CP = " + json.dumps(data, ensure_ascii=False) + ";"]
    if hour_data is not None:
        parts.append("window.HEAT_CP_HOUR = " + json.dumps(hour_data, ensure_ascii=False) + ";")
    elif hour_blob:
        parts.append(hour_blob.lstrip("\n"))
    js.write_text("\n".join(parts) + "\n", encoding="utf-8")
    # cache-bust CDN Pages (data.js + stamp HTML — le CDN .io garde souvent un HTML stale)
    from datetime import datetime, timezone

    build_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    data_v = f"{js.stat().st_size}-{build_id}"
    stamp = (
        f'\n<meta name="heat-build" content="{build_id}">'
        f'\n<!-- heat-build {build_id} lec-grid -->'
    )
    foot = f'<p class="cap" style="opacity:.7">build {build_id}</p>'
    html_main = RAPPORT_TMPL.replace('src="data.js"', f'src="data.js?v={data_v}"')
    html_mod = MOD_RAPPORT_TMPL.replace('src="data.js"', f'src="data.js?v={data_v}"')
    html_main = html_main.replace("</title>", "</title>" + stamp, 1)
    html_mod = html_mod.replace("</title>", "</title>" + stamp, 1)
    if "</body>" in html_main:
        html_main = html_main.replace("</body>", foot + "\n</body>", 1)
    if "</body>" in html_mod:
        html_mod = html_mod.replace("</body>", foot + "\n</body>", 1)
    (out_dir / "BUILD.txt").write_text(build_id + "\n", encoding="utf-8")

    written: list[Path] = []
    rapport = out_dir / "rapport.html"
    rapport.write_text(html_main, encoding="utf-8")
    written.append(rapport)

    # hub des rapports par modalité
    keys = [m["key"] for m in data.get("modalities") or []]
    for key in keys:
        path = out_dir / f"rapport_{key}.html"
        path.write_text(html_mod.replace("__KEY__", key), encoding="utf-8")
        written.append(path)

    hub = out_dir / "rapports_index.html"
    tlab = (data.get("meta") or {}).get("time_bin_fr") or (data.get("meta") or {}).get("time_bin") or "temps"
    modes_fb = {
        "uut": f"émetteur × cible RT × {tlab}",
        "uurlt": f"émetteur × URL × {tlab}",
        "uudom": f"émetteur × domaine × {tlab}",
        "uht": f"émetteur × hashtag × {tlab}",
        "ubigram": f"émetteur × n-gramme × {tlab}",
        "utrigram": f"émetteur × trigramme × {tlab}",
        "ubigram_orig": f"émetteur × n-gramme (hors RT) × {tlab}",
        "utrigram_orig": f"émetteur × trigramme (hors RT) × {tlab}",
        "uurlt_orig": f"émetteur × URL (hors RT) × {tlab}",
        "uudom_orig": f"émetteur × domaine (hors RT) × {tlab}",
        "uht_orig": f"émetteur × hashtag (hors RT) × {tlab}",
        "ucort": f"émetteur × publication cible co-RT × {tlab}",
        "ucd": f"émetteur × jour création × {tlab}",
        "ucdrt": "émetteur × jour création × cible RT",
        "ucdng": "émetteur × jour création × n-gramme",
        "ubio": f"émetteur × n-gramme bio × {tlab}",
        "ubio_ht": f"émetteur × hashtag bio × {tlab}",
        "uname": f"émetteur × token display name × {tlab}",
        "umed_orig": f"émetteur × type média (hors RT) × {tlab}",
        "umedurl_orig": f"émetteur × URL média (hors RT) × {tlab}",
        "coupled_cort_ubigram_orig": f"(émetteur × n-gramme hors RT × {tlab})  ∥  (émetteur × publication cible co-RT × {tlab})",
        "coupled_cort_utrigram_orig": f"(émetteur × trigramme hors RT × {tlab})  ∥  (émetteur × publication cible co-RT × {tlab})",
        "coupled_ucd_uut": f"(émetteur × jour création × {tlab})  ∥  (émetteur × cible RT × {tlab})",
        "coupled_ucd_ucort": f"(émetteur × jour création × {tlab})  ∥  (émetteur × publication cible co-RT × {tlab})",
        "coupled_ubio_ucort": f"(émetteur × n-gramme bio × {tlab})  ∥  (émetteur × publication cible co-RT × {tlab})",
        "coupled_umed_ucort": f"(émetteur × type média hors RT × {tlab})  ∥  (émetteur × publication cible co-RT × {tlab})",
        "coupled_umed_ubigram_orig": f"(émetteur × type média hors RT × {tlab})  ∥  (émetteur × n-gramme hors RT × {tlab})",
        "coupled_ubigram_uurlt": f"(émetteur × n-gramme × {tlab})  ∥  (émetteur × URL × {tlab})",
        "coupled_ucort_uurlt_orig": f"(émetteur × publication cible co-RT × {tlab})  ∥  (émetteur × URL (hors RT) × {tlab})",
        "coupled_ucd_ubio": f"(émetteur × jour création × {tlab})  ∥  (émetteur × n-gramme bio × {tlab})",
        "coupled_uurlt_ucort": f"(émetteur × URL × {tlab})  ∥  (émetteur × publication cible co-RT × {tlab})",
        "coupled_uht_umed_orig": f"(émetteur × hashtag × {tlab})  ∥  (émetteur × type média (hors RT) × {tlab})",
        "coupled_uut_uurlt": f"(émetteur × URL × {tlab})  ∥  (émetteur × cible RT × {tlab})",
        "coupled_uut_ubigram": f"(émetteur × n-gramme × {tlab})  ∥  (émetteur × cible RT × {tlab})",
    }
    rows = []
    for m in data.get("modalities") or []:
        top = ((m.get("aggregate") or {}).get("top_actors") or [{}])[0].get("label", "—")
        modes = m.get("modes") or modes_fb.get(m["key"]) or m.get("label") or m["key"]
        rows.append(
            f'<li><a href="rapport_{m["key"]}.html"><b>{modes}</b></a>'
            f' <code style="color:#5a6570">{m["key"]}</code> (top {top})</li>'
        )
    hub.write_text(
        f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>HEAT · Index rapports CP</title>
<style>
body{{margin:0;font:15px/1.5 Segoe UI,system-ui,sans-serif;background:#eef1f4;color:#15202b}}
header{{background:linear-gradient(135deg,#14323f,#0f6e6a);color:#f4faf9;padding:22px 28px}}
main{{max-width:800px;margin:0 auto;padding:18px}}
.panel{{background:#fff;border:1px solid #d5dde5;border-radius:12px;padding:16px}}
a{{color:#1f4e79}}
</style></head><body>
<header><h1>Index des rapports CP — HEAT canicule</h1>
<p>{(data.get("meta") or {}).get("window","")}</p></header>
<main class="panel">
  <p><a href="rapport.html"><b>Rapport complet</b></a> (toutes modalités + graphiques comparatifs)</p>
  <p><a href="index.html">Explorateur interactif</a></p>
  <h2>Par modalité</h2>
  <ol>{''.join(rows)}</ol>
</main></body></html>
""",
        encoding="utf-8",
    )
    written.append(hub)
    return written


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=ROOT, help="Dossier run journalier (payload + rapport)")
    p.add_argument(
        "--hour-out",
        type=Path,
        default=None,
        help="Dossier run horaire (payload) fusionné dans data.js → HEAT_CP_HOUR",
    )
    args = p.parse_args()
    paths = write_reports(args.out.resolve(), hour_dir=args.hour_out.resolve() if args.hour_out else None)
    print(f"OK — {len(paths)} fichiers" + (f" (+ hour {args.hour_out.name})" if args.hour_out else ""))
    for path in paths:
        print(f"  {path.name}")


if __name__ == "__main__":
    main()
