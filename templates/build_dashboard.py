#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_dashboard.py — 从 data.json + assets/ 生成自包含《个人健康看板》单文件 HTML。

包含：6 视图分段导航、本期要点、健康三环、12 身体支柱卡、人体图（聚光灯放大+复位+系统图层）、
行动清单、指标趋势分组切换卡（正常带+达标状态机+较上次+十年正常徽章）、随访发现分组卡（数值小图）、
生活方式（体重面积图+体成分+建议卡）、基因（免责声明）、报告列表。
动效：fadeUp 阶梯入场 / draw 折线描边 / growY 柱 / hpulse 热点 / pulseDot 状态点，含 reduced-motion 降级。

用法：
    python3 build_dashboard.py --data mydata.json --out 健康看板.html [--assets ../assets]
生成后按 references/validation.md 跑 4 道闸门（重点：切换卡与人体图真实点击断言）。
"""
import argparse, base64, json, os, sys

def b64(path):
    with open(path, "rb") as f:
        return "data:image/webp;base64," + base64.b64encode(f.read()).decode()

def load_assets(d):
    body = os.path.join(d, "body.webp")
    if not os.path.exists(body):
        sys.exit(f"缺少人体底图 {body}（见 references/body-map.md）")
    imgs = {"BODYIMG": b64(body)}
    for fn in sorted(os.listdir(d)):
        if fn.startswith("sys") and fn.endswith(".webp"):
            imgs["SYS" + fn[3:-5]] = b64(os.path.join(d, fn))
    return imgs

HTML = r"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:#f5f5f7;--card:#fff;--ink:#1d1d1f;--body:rgba(0,0,0,.8);--sub:rgba(0,0,0,.5);
--ter:rgba(0,0,0,.32);--blue:#0071e3;--link:#0066cc;--sep:rgba(60,60,67,.12);
--glass:rgba(245,245,247,.72);--ok:#34c759;--warn:#ff9500;--bad:#ff3b30;--gray:#8e8e93;--r:14px;
--mono:ui-monospace,'SF Mono',Menlo,monospace}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:-apple-system,"SF Pro Text","PingFang SC","Microsoft YaHei",sans-serif;
background:var(--bg);color:var(--ink);padding-bottom:48px}
header{position:sticky;top:0;z-index:9;backdrop-filter:saturate(180%) blur(20px);
background:var(--glass);border-bottom:1px solid var(--sep);padding:10px clamp(14px,4vw,40px)}
.seg{display:inline-flex;background:rgba(120,120,128,.12);border-radius:10px;padding:3px}
.seg button{border:0;background:transparent;padding:6px 14px;border-radius:8px;font-size:13px;
color:var(--body);cursor:pointer}
.seg button.on{background:#fff;color:var(--ink);box-shadow:0 1px 4px rgba(0,0,0,.08);font-weight:600}
main{max-width:1080px;margin:0 auto;padding:0 clamp(14px,4vw,40px)}
h1{font-size:26px;margin:22px 0 2px}h2{font-size:15px;color:var(--sub);margin:0 0 12px;font-weight:600}
.meta{color:var(--sub);font-size:13px;margin-bottom:18px}
.card{background:var(--card);border:1px solid var(--sep);border-radius:var(--r);
box-shadow:0 1px 4px rgba(0,0,0,.05);padding:16px 20px;margin-bottom:16px;
animation:fadeUp .5s cubic-bezier(.2,.7,.2,1) both}
.brief li{margin:6px 0;font-size:14px}
.ringrow{display:flex;gap:22px;flex-wrap:wrap;align-items:center}
.ringbox{text-align:center}.ringbox .rn{font-size:13px;color:var(--sub);margin-top:4px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.pillar{background:var(--card);border:1px solid var(--sep);border-radius:var(--r);padding:12px 14px;
font-size:13px;cursor:pointer;animation:fadeUp .5s cubic-bezier(.2,.7,.2,1) both}
.pillar b{display:flex;align-items:center;gap:6px;font-size:14px}
.dot{width:8px;height:8px;border-radius:50%;display:inline-block}
.dot.ok{background:var(--ok)}.dot.mid{background:var(--warn)}.dot.high{background:var(--bad)}
.dot.low,.dot.gap{background:var(--gray)}
.dot.ok{animation:pulseDot 2.2s infinite}
.pillar .st{color:var(--sub);margin-top:6px;line-height:1.5}
.tone-ok{border-left:3px solid var(--ok)}.tone-mid{border-left:3px solid var(--warn)}
.tone-high{border-left:3px solid var(--bad)}.tone-low{border-left:3px solid var(--gray)}
.tone-gap{border-left:3px dashed var(--gray)}
/* 人体图 */
.b3dwrap{display:grid;grid-template-columns:minmax(280px,420px) 1fr;gap:18px;align-items:start}
.b3d{position:relative;overflow:hidden;border-radius:var(--r);background:#fff;border:1px solid var(--sep)}
.bodyfig{display:block;width:100%;height:auto}
.zoomLayer{transition:transform .55s cubic-bezier(.25,.8,.3,1);transform-origin:0 0}
.bimg{opacity:1}.spot{opacity:0;transition:opacity .4s}
.bimg,.syslayer,.spot{pointer-events:none}   /* 覆盖层不许挡热点点击 */
.b3d.zoomed .spot{opacity:1}
.syslayer{opacity:0;transition:opacity .4s}.syslayer.on{opacity:1}
.b3d.sys .bimg{opacity:.25}
.hs{cursor:pointer}.hs .ring{fill:none;stroke-width:2}
.hs .core{stroke:#fff;stroke-width:2}
.hs .halo{fill:none;stroke-width:2;opacity:.6;animation:hpulse 1.8s ease-out infinite}
.hs.focus .core{stroke-width:3}
.hlab{font-size:14px;fill:var(--ink);paint-order:stroke;stroke:#fff;stroke-width:3px;font-weight:600}
.breset{position:absolute;top:10px;right:10px;z-index:3;border:1px solid var(--sep);background:rgba(255,255,255,.9);
border-radius:8px;padding:5px 10px;font-size:12px;cursor:pointer;display:none}
.b3d.zoomed .breset,.b3d.sys .breset{display:block}
.bhint2{position:absolute;top:10px;left:10px;z-index:3;font-size:11px;color:var(--sub);
background:rgba(255,255,255,.85);border-radius:6px;padding:3px 8px;display:none}
.b3d.zoomed .bhint2{display:block}
.bdetail{font-size:13px}.bdetail h3{margin:0 0 8px;font-size:15px}
.bdetail .row{margin:8px 0;line-height:1.6;color:var(--body)}
.bdetail .gap{color:var(--gray)}
.bdetail ul{margin:6px 0;padding-left:18px}
/* 趋势切换卡 */
.tcard{position:relative}
.lvp{display:inline-flex;background:rgba(120,120,128,.1);border-radius:9px;padding:3px;margin-bottom:8px}
.lvp button{border:0;background:transparent;padding:5px 12px;border-radius:7px;font-size:13px;cursor:pointer;color:var(--body)}
.lvp button.active{background:#fff;color:var(--ink);font-weight:600;box-shadow:0 1px 3px rgba(0,0,0,.08)}
.chhead{display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:8px}
.ch-name{font-size:14px;color:var(--sub)}
.ch-num{font-size:34px;font-weight:700;font-family:var(--mono)}
.ch-num .u{font-size:13px;color:var(--sub);font-weight:400;margin-left:4px}
.ch-stat{font-size:13px;text-align:right}
.ch-stat .d{color:var(--sub);margin-left:10px}
.c-ok{color:var(--ok)}.c-opt{color:var(--blue)}.c-high{color:var(--bad)}.c-low{color:var(--warn)}.c-idle{color:var(--gray)}
.trendsvg .band{fill:rgba(52,199,89,.08)}
.trendsvg .ln{fill:none;stroke:#1d1d1f;stroke-width:2;stroke-linecap:round}
.trendsvg .ln2{fill:none;stroke:#0071e3;stroke-width:2;stroke-linecap:round}
.trendsvg .pt{stroke:#fff;stroke-width:1.5}
.trendsvg .xl{font-size:10px;fill:var(--ter)}
.chfoot{display:flex;justify-content:space-between;font-size:12px;color:var(--sub);margin-top:4px}
.chfoot .best{color:var(--warn)}
.ybadge{border:0;background:none;font-size:12px;color:var(--sub);border-bottom:1px dashed var(--sep);cursor:help}
.hide{display:none!important}
.drawline{stroke-dasharray:var(--len);stroke-dashoffset:var(--len);animation:draw 1.1s ease forwards}
/* 随访 */
.fgroup{margin-bottom:18px}
.fcard{border-left:3px solid var(--warn)}
.fcard .fh{display:flex;justify-content:space-between;gap:8px;align-items:center}
.fcard .fs{font-size:13px;color:var(--sub);margin:4px 0}
.pri{font-size:11px;border-radius:6px;padding:2px 8px;white-space:nowrap}
.pri-高{background:rgba(255,59,48,.12);color:#c0271f}
.pri-中{background:rgba(255,149,0,.14);color:#9a5b00}
.pri-低{background:rgba(120,120,128,.12);color:var(--sub)}
.wra{font-size:13px;line-height:1.7;color:var(--body)}
.wra b{color:var(--ink)}
/* 生活方式 */
.chips{display:flex;gap:10px;flex-wrap:wrap}
.chip{background:var(--bg);border-radius:10px;padding:8px 14px;font-size:13px}
.chip .v{font-weight:700;font-family:var(--mono);font-size:16px;display:block}
.lifearea .ln{fill:none;stroke:var(--blue);stroke-width:2}
.lifearea .ar{fill:rgba(0,113,227,.08)}
.rxcard{font-size:13px;line-height:1.7}
.rxcard .why{color:var(--sub)}
/* 其他 */
.actions .grp{margin-bottom:12px}.actions h3{font-size:13px;color:var(--sub);margin:0 0 6px}
.actions li{margin:6px 0;font-size:14px}
footer{max-width:1080px;margin:26px auto 0;padding:0 clamp(14px,4vw,40px);color:var(--ter);font-size:12px;line-height:1.7}
@keyframes fade{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@keyframes fadeUp{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
@keyframes growY{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes growX{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes hpulse{0%{opacity:.6;r:12}70%{opacity:0;r:20}100%{opacity:0;r:20}}
@keyframes pulseDot{0%{box-shadow:0 0 0 0 rgba(52,199,89,.5)}70%{box-shadow:0 0 0 7px rgba(52,199,89,0)}100%{box-shadow:0 0 0 0 rgba(52,199,89,0)}}
@media(max-width:960px){.grid{grid-template-columns:repeat(2,1fr)}.b3dwrap{grid-template-columns:1fr}h1{font-size:22px}}
@media(max-width:560px){.grid{grid-template-columns:1fr}.ch-num{font-size:28px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}
.drawline{stroke-dashoffset:0!important}}
</style></head><body>
<header><div class="seg" id="seg"></div></header>
<main id="root"></main>
<footer id="foot"></footer>
<script>
const DATA=__DATA__;
const BODYIMG="__BODYIMG__";
const BODYSYS=__BODYSYS__;
const VIEWS=[["home","总览"],["trend","指标趋势"],["find","随访发现"],["gene","基因"],["life","生活方式"],["pdf","报告原件"]];
const el=id=>document.getElementById(id);
const esc=s=>(""+s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const TONE={ok:{c:"var(--ok)",w:"健康"},mid:{c:"var(--warn)",w:"需随访"},high:{c:"var(--bad)",w:"需复查"},low:{c:"var(--gray)",w:"观察"},gap:{c:"var(--gray)",w:"数据缺口"}};
/* ---------- 状态机（content-rules §1） ---------- */
function stat(v,t){if(v==null)return{tone:"idle",txt:"无数据"};
 let pos=v>t.band.hi?"偏高":(v<t.band.lo?"偏低":"达标"),tag="",tone;
 if(pos==="达标"&&t.opt){tag=(v>=t.opt.lo&&v<=t.opt.hi)?"已达最佳":"可更优";}
 tone=pos!=="达标"?(pos==="偏高"?"high":"low"):(tag==="已达最佳"?"opt":"ok");
 return{tone,txt:pos+(tag?" · "+tag:"")};}
function series(data,key){const ks=Object.keys(data[key]||{}).sort();return ks.map(k=>({x:k,v:data[key][k]})).filter(p=>p.v!=null);}
/* ---------- 趋势 SVG（正常带+描边动画） ---------- */
function trendSVG(t){const W=560,H=170,pl=34,pr=14,pt=14,pb=26;
 const ss=(t.series||[{key:Object.keys(t.data)[0],color:"#1d1d1f",name:t.title}]).map(s=>({s,s2:series(t.data,s.key)}));
 const all=ss.flatMap(o=>o.s2.map(p=>p.v));if(!all.length)return"<div class=hide></div>";
 let mn=Math.min(...all,t.band?t.band.lo:Infinity),mx=Math.max(...all,t.band?t.band.hi:-Infinity);
 const pad=(mx-mn)*.15||1;mn-=pad;mx+=pad;
 const xs=i=>pl+(W-pl-pr)*(ss[0].s2.length<2?.5:i/(ss[0].s2.length-1));
 const ys=v=>pt+(H-pt-pb)*(1-(v-mn)/(mx-mn));
 let g=`<svg class="trendsvg" viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;display:block;overflow:visible">`;
 if(t.band)g+=`<rect class="band" x="${pl}" y="${ys(t.band.hi).toFixed(1)}" width="${W-pl-pr}" height="${Math.max(1,ys(t.band.lo)-ys(t.band.hi)).toFixed(1)}" rx="3"/>`;
 ss.forEach((o,si)=>{const pts=o.s2;if(pts.length<2)return;
  const d=pts.map((p,i)=>`${i?"L":"M"}${xs(i).toFixed(1)},${ys(p.v).toFixed(1)}`).join(" ");
  const col=o.s.color&&o.s.color!=="#242424"?o.s.color:(si?"#0071e3":"#1d1d1f");
  g+=`<path class="drawline ${si?'ln2':'ln'}" data-d style="stroke:${col};--len:2000" d="${d}"/>`;});
 ss.forEach(o=>{o.s2.forEach((p,i)=>{const st=o.s.key===ss[0].s.key?stat(p.v,t):{tone:"ok"};
  const c=st.tone==="high"?"var(--bad)":st.tone==="low"?"var(--warn)":st.tone==="opt"?"var(--blue)":"#1d1d1f";
  g+=`<circle class="pt" cx="${xs(i).toFixed(1)}" cy="${ys(p.v).toFixed(1)}" r="3.5" fill="${c}"/>`;});});
 const n=ss[0].s2.length;
 ss[0].s2.forEach((p,i)=>{if(n>8&&i%2)return;g+=`<text class="xl" x="${xs(i).toFixed(1)}" y="${H-8}" text-anchor="middle">${esc(p.x)}</text>`;});
 return g+"</svg>";}
function tcard(t){const pills=(t.series||[]).map((s,i)=>`<button data-k="${i}" class="${i?"":"active"}">${esc(s.pill||s.name)}</button>`).join("");
 const bodies=(t.series||[]).map((s,i)=>{const pts=series(t.data,s.key);if(!pts.length)return"";
  const last=pts[pts.length-1],st=stat(last.v,t);let delta="";
  if(pts.length>1){const dd=+(last.v-pts[pts.length-2].v).toFixed(2);
   delta=`<span class="d">${dd>0?"↑":dd<0?"↓":"→"} ${Math.abs(dd)} 较上次</span>`;}
  const years=Object.keys(t.data[s.key]||{}).length;
  const allIn=Object.values(t.data[s.key]).every(v=>v!=null&&v>=t.band.lo&&v<=t.band.hi);
  return`<div class="lvbody ${i?"hide":""}" data-b="${i}">
   <div class="chhead"><div><div class="ch-name">${esc(s.name||t.title)} ${esc(t.unit)}</div>
   <div class="ch-num">${last.v}<span class="u">${esc(t.unit)}</span></div></div>
   <div class="ch-stat"><span class="c-${st.tone}">● ${st.txt}</span>${delta}</div></div>
   ${trendSVG({...t,series:[s]})}
   <div class="chfoot"><span>${esc(t.band.label||"")}${t.opt?` · <span class="best">${esc(t.opt.label||"最佳")}</span>`:""}</span>
   ${allIn&&years>=5?`<button class="ybadge" title="连续 ${years} 次检测均在正常范围内">${years} 年正常</button>`:""}</div></div>`;}).join("");
 return`<div class="card tcard" data-t="${esc(t.id)}"><h2>${esc(t.title)}</h2>
  ${t.series&&t.series.length>1?`<div class="lvp">${pills}</div>`:""}${bodies}</div>`;}
/* ---------- 人体图 ---------- */
function bodySVG(){let hs="";
 (DATA.pillars||[]).forEach((p,i)=>{const xy=(DATA.pill_pos||[])[i];if(!xy)return;
  const col=(DATA.pillar_colors||[])[i]||"#8e8e93";
  hs+=`<g class="hs" data-i="${i}" transform="translate(${xy[0]},${xy[1]})">
   <circle class="halo" r="12" stroke="${col}"/><circle class="ring" r="10" stroke="${col}"/>
   <circle class="core" r="6" fill="${col}"/>
   <text class="hlab" y="-21" text-anchor="middle">${esc(p.n.split("·")[0].trim())}</text></g>`;});
 return`<div class="b3d"><button class="breset" type="button">↺ 复位</button>
  <div class="bhint2">已放大 · 点其他部位继续查看，或点右上「复位」缩回</div>
  <svg class="bodyfig" viewBox="0 0 600 900"><defs>
  <radialGradient id="spotg"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
  <mask id="spotmask" maskUnits="userSpaceOnUse" x="0" y="0" width="600" height="900">
  <circle id="spotc" cx="300" cy="221" r="92" fill="url(#spotg)"/></mask></defs>
  <g class="zoomLayer"><image class="bimg" href="${BODYIMG}" width="600" height="900" preserveAspectRatio="xMidYMid meet"/>
  <image class="syslayer sl0" width="600" height="900" preserveAspectRatio="xMidYMid meet"/>
  <image class="syslayer sl1" width="600" height="900" preserveAspectRatio="xMidYMid meet"/>
  <image class="spot" href="${BODYIMG}" width="600" height="900" preserveAspectRatio="xMidYMid meet" mask="url(#spotmask)"/>
  ${hs}</g></svg></div>`;}
function bindBody(){const wrap=document.querySelector(".b3d");if(!wrap)return;
 const zl=wrap.querySelector(".zoomLayer"),sc=document.getElementById("spotc");
 const dots=[...wrap.querySelectorAll(".hs")],det=el("bdetail");const S=2.4;
 function reset(){zl.style.transform="";wrap.classList.remove("zoomed","sys");
  wrap.querySelectorAll(".syslayer").forEach(l=>l.classList.remove("on"));
  dots.forEach(d=>d.classList.remove("focus"));if(det)det.innerHTML=pillarDetail(cur);}
 let cur=null;
 dots.forEach(d=>d.addEventListener("click",()=>{const i=+d.dataset.i;cur=i;
  const xy=(DATA.pill_pos||[])[i];if(!xy)return;
  const sysImg=BODYSYS["SYS"+i];
  if(sysImg){wrap.classList.remove("zoomed");wrap.classList.add("sys");
   const l0=wrap.querySelector(".sl0");l0.setAttribute("href",sysImg);l0.classList.add("on");
   if(det)det.innerHTML=pillarDetail(i);return;}
  wrap.classList.remove("sys");wrap.querySelectorAll(".syslayer").forEach(l=>l.classList.remove("on"));
  zl.style.transform=`translate(${(300-S*xy[0]).toFixed(1)}px,${(450-S*xy[1]).toFixed(1)}px) scale(${S})`;
  if(sc){sc.setAttribute("cx",xy[0]);sc.setAttribute("cy",xy[1]);}
  wrap.classList.add("zoomed");dots.forEach(x=>x.classList.remove("focus"));d.classList.add("focus");
  if(det)det.innerHTML=pillarDetail(i);}));
 wrap.querySelector(".breset").addEventListener("click",reset);
 if(det)det.innerHTML=pillarDetail(null);}
function pillarDetail(i){const p=(DATA.pillars||[])[i];if(!p)return`<div class="bdetail"><h3>点击身体部位</h3><div class="row">查看该系统支柱的当前结论、数据缺口与下一步建议。</div></div>`;
 const tn=TONE[p.tone]||TONE.gap;
 return`<div class="bdetail"><h3>${esc(p.n)} <span class="dot ${p.tone}"></span> <span style="font-size:12px;color:${tn.c}">${tn.w}</span></h3>
 <div class="row">${esc(p.status)}</div>${p.gap&&p.gap!=="—"?`<div class="row gap">缺口：${esc(p.gap)}</div>`:""}
 ${(p.next||[]).length?`<div class="row"><b>下一步</b><ul>${p.next.map(x=>`<li>${esc(x)}</li>`).join("")}</ul></div>`:""}</div>`;}
/* ---------- 三环 ---------- */
function ringsSVG(){return(DATA.rings||[]).map(r=>{const total=r.checks.length,
 ok=r.checks.filter(c=>c[1]).length,frac=total?ok/total:0,C=2*Math.PI*44;
 return`<div class="ringbox"><svg class="ringsvg" viewBox="0 0 120 120" width="96" height="96">
  <circle cx="60" cy="60" r="44" fill="none" stroke="var(--sep)" stroke-width="10"/>
  <circle class="drawline" style="--len:${C.toFixed(1)};animation-delay:.2s" cx="60" cy="60" r="44" fill="none"
   stroke="${r.color}" stroke-width="10" stroke-linecap="round" transform="rotate(-90 60 60)"
   stroke-dasharray="${(C*frac).toFixed(1)} ${C.toFixed(1)}"/>
  <text x="60" y="66" text-anchor="middle" font-size="20" font-weight="700">${ok}/${total}</text></svg>
  <div class="rn">${esc(r.name)}</div></div>`;}).join("");}
/* ---------- 视图 ---------- */
function vHome(){const d=DATA;let i=0;
 return`<h1>${esc(d.person.name)} 的健康全景</h1><div class="meta">${d.person.age} 岁 · 最近报告 ${esc(d.person.latest)} · 共 ${d.person.reports} 份</div>
 ${(d.brief||[]).length?`<div class="card"><h2>本期要点</h2><ul class="brief">${d.brief.map(b=>`<li>${esc(b)}</li>`).join("")}</ul></div>`:""}
 <div class="card"><h2>系统状态</h2><div class="ringrow">${ringsSVG()}
 <div style="font-size:13px;color:var(--sub)">环上数字 = 达标项 / 纳入项</div></div></div>
 <div class="card"><h2>身体支柱 · 点人体图或卡片查看</h2><div class="grid">
 ${(d.pillars||[]).map((p,i)=>`<div class="pillar tone-${p.tone}" data-p="${i}" style="animation-delay:${i*40}ms">
  <b><span class="dot ${p.tone}"></span>${esc(p.n)}</b><div class="st">${esc((p.status||"").slice(0,60))}…</div></div>`).join("")}</div></div>
 <div class="card"><h2>人体地图</h2><div class="b3dwrap">${bodySVG()}<div id="bdetail"></div></div></div>
 ${(d.actions||[]).length?`<div class="card actions"><h2>行动清单</h2>${d.actions.map(g=>`<div class="grp"><h3>${esc(g.h)}</h3><ul>${g.items.map(x=>`<li><span class="pri pri-${x.p}">${x.p}</span> <b>${esc(x.t)}</b> — ${esc(x.w)}</li>`).join("")}</ul></div>`).join("")}</div>`:""}`;}
function vTrend(){return`<h1>指标趋势</h1><div class="meta">阴影带 = 报告单参考区间；点 pill 切换同组指标</div>${(DATA.trends||[]).map(tcard).join("")}`;}
function vFind(){const g={};(DATA.imaging||[]).forEach(f=>{(g[f.cat||"其他"]=g[f.cat||"其他"]||[]).push(f);});
 return`<h1>随访发现</h1><div class="meta">影像与专项的持续观察项 · 按系统分组</div>${Object.entries(g).map(([cat,items])=>`<div class="fgroup"><h2>${esc(cat)}</h2>${items.map(f=>`<div class="card fcard"><div class="fh"><b>${esc(f.title)}</b><span class="pri pri-${f.pri||"低"}">${esc(f.pri||"低")}</span></div>
 <div class="fs">${esc(f.status)} · ${esc(f.last)}</div>${(f.num&&f.num.length>1)?miniLine(f):""}
 ${(f.w||f.r||f.a)?`<div class="wra">${f.w?`<b>是什么：</b>${esc(f.w)}<br>`:""}${f.r?`<b>风险：</b>${esc(f.r)}<br>`:""}${f.a?`<b>行动：</b>${esc(f.a)}`:""}</div>`:""}</div>`).join("")}</div>`).join("")}`;}
function miniLine(f){const pts=f.num,W=300,H=60;const vs=pts.map(p=>p[1]);
 let mn=Math.min(...vs),mx=Math.max(...vs);if(mx===mn){mx+=1;mn-=1;}
 const xs=i=>10+(W-20)*(pts.length<2?.5:i/(pts.length-1)),ys=v=>8+(H-26)*(1-(v-mn)/(mx-mn));
 const d=pts.map((p,i)=>`${i?"L":"M"}${xs(i).toFixed(1)},${ys(p[1]).toFixed(1)}`).join(" ");
 return`<svg class="trendsvg" viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;display:block" ><path class="drawline ln" style="--len:600" d="${d}"/>
 ${pts.map((p,i)=>`<circle class="pt" cx="${xs(i).toFixed(1)}" cy="${ys(p[1]).toFixed(1)}" r="3" fill="#1d1d1f"/><text class="xl" x="${xs(i).toFixed(1)}" y="${H-4}" text-anchor="middle">${esc(p[0])}</text>`).join("")}</svg>`;}
function vLife(){const d=DATA,h=d.health||{},sc=d.scale||{};
 let area="";if(h.series&&h.series.d&&h.series.d.length>1){const W=560,H=170,vs=h.series.wt||[],mn=Math.min(...vs)-1,mx=Math.max(...vs)+1;
  const xs=i=>34+(W-48)*i/(vs.length-1),ys=v=>14+(H-44)*(1-(v-mn)/(mx-mn));
  const ln=vs.map((v,i)=>`${i?"L":"M"}${xs(i).toFixed(1)},${ys(v).toFixed(1)}`).join(" ");
  area=`<svg class="lifearea" viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;display:block" ><path class="ar" d="${ln} L${xs(vs.length-1).toFixed(1)},${H-30} L34,${H-30} Z"/><path class="ln drawline" style="--len:2400" d="${ln}"/>
  <text class="xl" x="34" y="${H-12}">${esc(h.range?h.range[0]:"")}</text><text class="xl" x="${W-14}" y="${H-12}" text-anchor="end">${esc(h.range?h.range[1]:"")}</text></svg>`;}
 return`<h1>生活方式</h1>
 ${Object.keys(sc).length?`<div class="card"><h2>体成分 · ${esc(sc.source||"")}（${esc(sc.updated||"")}）</h2><div class="chips">
 ${[["体重",sc.weight_kg,"kg"],["体脂率",sc.body_fat_pct,"%"],["内脏脂肪",sc.visceral_fat,"级"],["骨骼肌",sc.muscle_kg,"kg"],["基础代谢",sc.bmr_kcal,"kcal"]].filter(x=>x[1]!=null).map(x=>`<div class="chip"><span class="v">${x[1]}<span style="font-size:11px">${x[2]}</span></span>${x[0]}</div>`).join("")}</div></div>`:""}
 ${area?`<div class="card"><h2>体重曲线（可穿戴设备）</h2>${area}</div>`:""}
 ${(d.life||[]).length?`<div class="card"><h2>处方式建议</h2>${d.life.map(l=>`<div class="rxcard" style="margin-bottom:12px"><b>${esc(l.icon||"•")} ${esc(l.d)}</b><br>${esc(l.rx)}<div class="why">${esc(l.why||"")}${l.avoid?" · 注意："+esc(l.avoid):""}</div></div>`).join("")}</div>`:""}
 ${(d.self||[]).length?`<div class="card"><h2>建议自述记录</h2><ul class="brief">${d.self.map(s=>`<li>${esc(s)}</li>`).join("")}</ul></div>`:""}`;}
function vGene(){const g=DATA.gene;return`<h1>基因</h1>${g?`<div class="card"><h2>说明</h2><div class="wra">${esc(g.disclaimer||"")}</div>
 ${(g.sources||[]).length?`<div style="margin-top:10px">${g.sources.map(s=>`<span class="chip">${esc(s.name)} · ${esc(s.status)}</span>`).join(" ")}</div>`:""}</div>
 ${(g.life||[]).length?`<div class="card"><h2>基因 → 生活方式</h2><ul class="brief">${g.life.map(x=>`<li>${esc(x)}</li>`).join("")}</ul></div>`:""}`:`<div class="card">待接入</div>`}`;}
function vPdf(){const p=DATA.pdfs||[];return`<h1>报告原件</h1><div class="card">${p.length?`<ul class="brief">${[...p].sort((a,b)=>b.date.localeCompare(a.date)).map(x=>`<li><span class="pri pri-低">${esc(x.kind)}</span> <b>${esc(x.date)}</b> — ${esc(x.title)}（${x.pages} 页）</li>`).join("")}</ul><div class="fs" style="color:var(--ter);font-size:12px">出于隐私，本看板默认不内联报告原件图片；如需内置请自行确认分享范围。</div>`:"待接入"}</div>`;}
/* ---------- 绑定 ---------- */
function bindSwitch(){document.querySelectorAll(".tcard").forEach(c=>{
 c.querySelectorAll(".lvp button").forEach(b=>b.addEventListener("click",()=>{
  c.querySelectorAll(".lvp button").forEach(x=>x.classList.remove("active"));b.classList.add("active");
  c.querySelectorAll(".lvbody").forEach(x=>x.classList.add("hide"));
  c.querySelector(`.lvbody[data-b="${b.dataset.k}"]`).classList.remove("hide");
  c.querySelectorAll(".lvbody:not(.hide) .drawline").forEach(redraw);}));});}
function redraw(){document.querySelectorAll(".lvbody:not(.hide) .drawline,.fgroup .drawline,.lifearea .drawline").forEach(p=>{
 const L=p.getTotalLength?p.getTotalLength():0;if(!L)return;
 p.style.setProperty("--len",L);p.style.animation="none";void p.getBoundingClientRect();p.style.animation="";});}
function bindPillars(){document.querySelectorAll(".pillar").forEach(p=>p.addEventListener("click",()=>{
 const dot=document.querySelector(`.hs[data-i="${p.dataset.p}"]`);if(dot)dot.dispatchEvent(new Event("click"));
 document.querySelector(".b3d").scrollIntoView({block:"center"});}));}
const VIEWMETA={home:[vHome,()=>{bindPillars();bindBody();}],trend:[vTrend,()=>{bindSwitch();redraw();}],
 find:[vFind,()=>redraw()],gene:[vGene,null],life:[vLife,()=>redraw()],pdf:[vPdf,null]};
function show(v){const[render,init]=VIEWMETA[v];el("root").innerHTML=render();
 el("foot").innerHTML="本看板为个人健康数据整理，仅供自我趋势参考，不构成医疗建议；异常项请遵医嘱复查。";
 document.querySelectorAll("#seg button").forEach(b=>b.classList.toggle("on",b.dataset.v===v));
 if(init)init();window.scrollTo(0,0);}
el("seg").innerHTML=VIEWS.map(v=>`<button data-v="${v[0]}">${v[1]}</button>`).join("");
document.querySelectorAll("#seg button").forEach(b=>b.addEventListener("click",()=>show(b.dataset.v)));
show("home");
</script></body></html>"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--assets", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"))
    ap.add_argument("--title", default="我的健康看板")
    args = ap.parse_args()

    data = json.load(open(args.data, encoding="utf-8"))
    imgs = load_assets(args.assets)
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    sysjs = json.dumps({k: v for k, v in imgs.items() if k != "BODYIMG"}, ensure_ascii=False)
    out = (HTML.replace("__TITLE__", data.get("title") or args.title)
               .replace("__DATA__", payload)
               .replace("__BODYIMG__", imgs["BODYIMG"])
               .replace("__BODYSYS__", sysjs))
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    open(args.out, "w", encoding="utf-8").write(out)
    print(f"已生成 {args.out}（{len(out)/1024:.0f} KB，自包含离线可开）")
    print("下一步：按 references/validation.md 跑 4 道闸门（切换卡与人体图必须真实点击断言）。")

if __name__ == "__main__":
    main()
