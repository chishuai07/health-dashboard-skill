# 信息架构与渲染模式（architecture）

## 六视图（单页 + 分段导航切换，非路由）
```
home  总览      —— 本期要点 + 健康三环 + 12 身体支柱卡 + 人体图(聚光灯) + 行动清单
trend 指标趋势  —— 分组切换卡（血脂/血压/肝酶/肾/血常规/甲状腺/血糖…）各含多年折线+正常带
find  随访发现  —— 影像随访按系统分组（甲状腺/肝胆/胃肠/胸部/泌尿/心脑/专项）+ 数值小图
gene  基因      —— 来源平台 + 免责声明 + 基因→生活方式建议
life  生活方式  —— 体重/体成分曲线 + 处方式建议卡 + 自述清单 + 未接入占位
pdf   报告原件  —— 报告列表（日期/种类）+ 面板切换（默认不内联真实报告）
```

## 视图注册与初始化绑定（VIEWMETA 模式）
```js
const VIEWS=[["home","总览"],["trend","指标趋势"],["find","随访发现"],
             ["gene","基因"],["life","生活方式"],["pdf","报告原件"]];
const VIEWMETA={
  home:[vHome, function(){ bindPillars(); bindBody(); bindActions(); }],
  trend:[vTrend, function(){ bindTrends(); bindSwitch(); }],   // ← 漏 bindSwitch 切换卡就失灵
  find:[vFind, function(){ bindFinds(); }],
  gene:[vGene, null],
  life:[vLife, function(){ bindLife(); }],
  pdf:[vPdf, function(){ bindPdf(); }],
};
function show(v){
  const [render,init]=VIEWMETA[v];
  root.innerHTML=render(DATA);
  if(init) init();          // 每次切视图都要重跑绑定
  root.querySelectorAll('[data-v]')...  // 更新导航 .on
}
```
**铁律**：视图是「innerHTML 重渲染」，事件绑定必须在每次渲染后的 `init()` 里做。渲染用了某组件（如 `switchCard`）但 `init` 忘了绑它的点击（`bindSwitch`）→ 卡片画出来但点了没反应，且**静态截图看不出**——这是本项目踩过的真实 bug，validation 闸门 3 专门用真点击兜底。

## 渲染函数约定
- 每个 `vXxx(DATA)` 返回 HTML 字符串，纯函数、不直接摸 DOM。
- 数据缺失的模块返回占位（「待接入」/「数据缺口」）而非抛错。
- 所有用户数据插入前 `esc()`（`&<>"` 转义）；数据 JSON 内联时 `</`→`<\/` 防提前闭合 script。
- 图表是 JS 生成的内联 SVG 字符串（`viewBox 0 0 W H; width:100%;height:auto;overflow:visible`），不引图表库。

## 组件清单（生成器 templates/build_dashboard.py 已实现）
| 组件 | 说明 | 关键 class |
|---|---|---|
| 分段导航 | 吸顶、glass 背景 | `.seg [data-v]` `.on` |
| 本期要点 | brief 数组 | `.brief` |
| 健康三环 | 3 个 SVG 环，达标占比 | `.ringsvg` |
| 身体支柱卡 | 12 张，tone 色 | `.pillar` `.tone-*` |
| 人体图 | 见 body-map.md | `.b3d .bodyfig .zoomLayer .spot` |
| 行动清单 | 本月/季度分组 + 优先级徽章 | `.action` `.pri-*` |
| 分组切换卡 | pill 组 + 多年折线 + 正常带 + 状态机 | `.tcard .lvp .lvbody .ch-num` |
| 随访卡 | 分组 + 数值小折线 + w/r/a | `.findcard` |
| 生活方式 | 体重面积图 + 体成分 chip | `.life` |
| 术语 tooltip | gloss 映射 | `.term` |

## 数据流
```
data.json ──(build_dashboard.py 读入)──> 聚合(按年/按类/达标计算) ──> 内联为 const DATA
        + assets/*.webp ──base64──> const BODYIMG / BODYSYS
                                        ↓
                              单文件 健康看板.html（自包含）
```
聚合尽量在 Python 侧算好（趋势点、达标状态、分组），JS 只做渲染/切换/交互，减少运行期复杂度与体积。

## 扩展位
- 加新指标组：往 `trends[]` 追加一条，切换卡自动生成。
- 加新身体支柱：`pillars[]` + `pillar_colors[]` + `pill_pos[]` 三者等长，人体图坐标需重标。
- 深色模式：只换 `:root` 三个基础色变量。
