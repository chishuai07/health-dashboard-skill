# 动效规格（animations）

7 组 `@keyframes`，全部轻量、纯 CSS/SVG，无动画库。原则：**入场一次性、状态用脉冲、图表用描边生长**，且必须尊重 `prefers-reduced-motion`。

## Keyframes 全集
```css
@keyframes fade    {from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@keyframes fadeUp  {from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
@keyframes growY   {from{transform:scaleY(0)}to{transform:scaleY(1)}}   /* 柱/环 */
@keyframes growX   {from{transform:scaleX(0)}to{transform:scaleX(1)}}   /* 横条 */
@keyframes draw    {to{stroke-dashoffset:0}}                            /* 折线/圆弧描边 */
@keyframes hpulse  {0%{opacity:.6;r:12}70%{opacity:0;r:20}100%{opacity:0;r:20}} /* SVG 热点扩散 */
@keyframes pulseDot{0%{box-shadow:0 0 0 0 rgba(52,199,89,.5)}
                    70%{box-shadow:0 0 0 7px rgba(52,199,89,0)}
                    100%{box-shadow:0 0 0 0 rgba(52,199,89,0)}}          /* 状态点呼吸 */
```

## 用途矩阵
| 元素 | 动画 | 参数 |
|---|---|---|
| 视图切换后的卡片/区块 | `fadeUp` | `.5s cubic-bezier(.2,.7,.2,1) both`，逐个 `animation-delay` 阶梯（i*40–60ms） |
| 浮层/抽屉淡入 | `fade` | `.3s ease` |
| 趋势柱、三环 | `growY` | `.7s cubic-bezier(.2,.7,.2,1) both`，`transform-origin:bottom` |
| 横向占比条 | `growX` | `.8–.9s cubic-bezier(.25,.8,.3,1) both`，`transform-origin:left` |
| 折线/圆环描边 | `draw` | `1.1s ease forwards`，配 `stroke-dasharray=len; stroke-dashoffset=len` |
| 人体图热点 | `hpulse` | `1.8s ease-out infinite`（SVG `<circle>` 的 `r` 动画） |
| 「达标」绿点/在线标记 | `pulseDot` | `2.2s infinite`（box-shadow 呼吸环） |

## 关键实现细节
- **draw 描边生长**：折线图渲染后取 `path.getTotalLength()`，设 `stroke-dasharray=dashoffset=len`，触发 `animation:draw 1.1s ease forwards` → 曲线从左到右画出。三环同理（周长=len）。
- **hpulse 用 SVG `r` 属性动画**：Chrome/Safari/FF 现代版本支持 `r` 作为可动画属性；热点是 `<circle class="hs">`，扩散点叠加其内。
- **growY/growX 靠 transform-origin**：柱 `transform-origin:bottom`、条 `:left`，否则缩放方向错。
- **阶梯入场**：给每个卡片 `style="animation-delay:${i*50}ms"`，配合 `both` 填充模式，避免闪一下再动。

## 无障碍降级（必做）
```css
@media (prefers-reduced-motion: reduce){
  *{animation:none!important;transition:none!important}
  /* draw 类需兜底把 dashoffset 归 0，否则线条不显示 */
  .drawline{stroke-dashoffset:0!important}
}
```
> 陷阱：`draw` 动画靠 dashoffset 从 len→0 显示线条；若只 `animation:none` 而不把 dashoffset 复位，reduced-motion 用户会看到**空白图表**。务必给描边元素兜底 `dashoffset:0`。

## 校验
- 断言折线最终可见（`getComputedStyle(path).strokeDashoffset` 动画后为 `0px` 或线条 bbox 有宽度）。
- 断言热点 `.hs` 存在 `hpulse`（computed `animation-name` 含 hpulse）。
- 切 `prefers-reduced-motion: reduce` 复测：图表仍渲染、无动画。
