# 人体图实现规格（body-map）

总览页的核心交互资产：一张 600×900 人体解剖图，点击某个身体支柱热点 → **放大并打一束聚光灯**到对应器官，其余区域压暗；可切换「系统图层」（骨骼/消化等叠加）。全部用 SVG + CSS transform 实现，无 canvas、无 3D 库。

## 素材（assets/）
- `body.webp`：人体底图（半透明 3D 解剖风，正面，含血管/心/肺/消化器官，白底）。构建时 base64 内联为 `BODYIMG`。
- `sys{N}.webp`：系统图层（透明背景，高亮某系统：如橙色消化道、银色骨骼），按支柱索引叠加。内联为 `BODYSYS` 映射 `{支柱序号: dataURL}`。
- 换自己的底图时：保持 **viewBox 0 0 600 900** 与 `preserveAspectRatio="xMidYMid meet"`，热点坐标 `PILL_POS` 要跟着重标。

## DOM 骨架
```html
<div class="b3d">
  <button class="breset">↺ 复位</button>
  <div class="bhint2">已放大 · 点其他部位继续查看，或点右上「复位」缩回</div>
  <svg class="bodyfig" viewBox="0 0 600 900">
    <defs>
      <radialGradient id="spotg"><stop offset="0" stop-color="#fff"/>
        <stop offset=".6" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
      <mask id="spotmask" maskUnits="userSpaceOnUse" x="0" y="0" width="600" height="900">
        <circle id="spotc" cx="300" cy="221" r="92" fill="url(#spotg)"/>
      </mask>
    </defs>
    <g class="zoomLayer">
      <image class="bimg"  href="${BODYIMG}" width="600" height="900"/>
      <image class="syslayer sl0" width="600" height="900"/>
      <image class="syslayer sl1" width="600" height="900"/>
      <image class="spot"  href="${BODYIMG}" width="600" height="900" mask="url(#spotmask)"/>
      ${hs} <!-- 热点 <g> 组 -->
    </g>
  </svg>
</div>
```
- 三层 image：底图 `bimg` → 系统图层 `sl0/sl1`（`.on` 时显示）→ 聚光灯层 `spot`（同一底图但套 `spotmask`，只有 mask 圆内可见，形成「亮斑」）。
- 热点 `hs`：每个支柱一个 `<g>`，含脉冲点 + `<text class="hlab">` 短名（`n.split("·")[0]`）。`SYS[i]` 命中的支柱走图层、不画点。

## 交互（bindBody）
```js
const S = 2.4;                              // 放大倍率
function organFocus(i){
  const xy = PILL_POS[i]; if(!xy){reset();return;}
  const tx = 300 - S*xy[0], ty = 450 - S*xy[1];   // 把器官移到画布中心(300,450)
  zoomLayer.style.transform = `translate(${tx}px,${ty}px) scale(${S})`;
  spotc.setAttribute('cx', xy[0]); spotc.setAttribute('cy', xy[1]); // 聚光灯跟到该点
  wrap.classList.add('zoomed');
}
```
- 缩放中心固定为画布中点 (300,450)；`spotc` 圆心随热点移动，`r=92` 控制光斑大小。
- 复位：`transform:none` + 移除 `.zoomed/.sys` + 关图层 + 清 `.focus`。
- 系统图层模式：点侧栏「系统」按钮 → `wrap.classList.add('sys')` + 给 `sl0/sl1` 赋对应 `sys{N}` 图并 `.on`，与聚光灯互斥（`organFocus` 会先 `layersOff()`）。

## PILL_POS 坐标（600×900 画布，随底图重标）
```
0 心血管[307,219] 1 代谢[338,336] 2 肝胆[276,286] 3 甲状腺[300,119]
4 肺[259,212] 5 胃肠[298,374] 6 泌尿[300,437] 7 血液[352,286]
8 肿瘤[300,300] 9 骨骼[272,592] 10 眼口[300,52] 11 疫苗家族[204,246]
```

## 校验要点
- 点击任一热点后，`zoomLayer` 的 `transform` 必须变为带 `scale(2.4)`，且 `spotc` 的 cx/cy 改变——**这是 validation 的必断言项**，静态截图证明不了聚光灯跟点。
- 复位后 `transform` 归位、`.zoomed` 移除。
- 底图与图层同为 600×900，缩放后不露边（`overflow:visible` 关掉可避免裁切）。
