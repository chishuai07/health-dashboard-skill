# 设计令牌（design-tokens）

苹果 / iOS 系统风浅色主题。所有颜色走 CSS 变量，语义色统一，禁止硬编码散落的 hex（除图表系列色）。

## 根令牌
```css
:root{
  --bg:#f5f5f7; --card:#ffffff; --ink:#1d1d1f;
  --body:rgba(0,0,0,.8); --sub:rgba(0,0,0,.5); --ter:rgba(0,0,0,.32);
  --blue:#0071e3; --link:#0066cc; --sep:rgba(60,60,67,.12);
  --glass:rgba(245,245,247,.72);          /* 吸顶导航背景 */
  /* iOS system semantic */
  --ok:#34c759; --warn:#ff9500; --bad:#ff3b30; --gray:#8e8e93;
  --r:14px;
}
```
- 字体族：`-apple-system,"SF Pro Text","PingFang SC","Microsoft YaHei",sans-serif`；数字/日期用 `ui-monospace,'SF Mono',Menlo,monospace`。
- 主色 `--blue #0071e3`（苹果蓝）；链接 `--link #0066cc`。

## 语义色映射（与 tone 联动）
| tone | 变量 | 用途 |
|---|---|---|
| ok | `--ok #34c759` | 健康、达标点、成功徽章 |
| mid | `--warn #ff9500` | 需随访、待看清强调、正常带上沿 |
| high | `--bad #ff3b30` | 需复查、超阈值 |
| low/gap | `--gray #8e8e93` | 观察、数据缺口（虚线） |

优先级徽章 `PRI`：`高`→红底 `rgba(255,59,48,.12)` 字 `#c0271f`；`中`→橙底 `rgba(255,149,0,.14)` 字 `#9a5b00`；`低`→灰。

## 组件基元
- **卡片 `.card`**：白底、`1px solid var(--sep)`、`border-radius:var(--r)`、`box-shadow:0 1px 4px rgba(0,0,0,.05)`；分区间距 14–16px。
- **吸顶分段导航**：`position:sticky;top:0`、`backdrop-filter:saturate(180%) blur(20px)`、`background:var(--glass)`；`[data-v]` 段按钮，`.on` 高亮 `--blue`。视图集：`home 总览 / trend 指标趋势 / find 随访发现 / gene 基因 / life 生活方式 / pdf 报告原件`。
- **切换卡（分组 pill）**：`.lvp` 组（如 TC/TG/HDL/LDL），`.active` 用 `--ink` 底白字；对应 `.lvbody` 非选中加 `.hide`。
- **数值大字**：`.ch-num .nv` 大号等宽；单位 `.u` 小号 `--sub`；差值行 `↑/↓/→ N 较上次`。
- **三环 `.ringsvg`**：`viewBox 0 0 120 120`，`stroke-linecap:round`，环色取 `rings[].color`，缺口用 `--sep`。
- **正常带**：趋势图里 `band.lo–hi` 画浅绿底纹（`rgba(52,199,89,.08)`），超带部分点标红/橙。

## 响应式断点
- ≤960px：多列网格转 1–2 列；导航文字收起只留图标+CTA；`h1` 32px。
- ≤560px：KPI 两列、数值 19px。
- ≤400px：KPI 单列、数值 24px。
- 人体图 `svg` 用 `width:100%;height:auto`，容器 `overflow:visible` 防缩放裁切。

## 排版层级
- 页标题 `h1` 26px；模块 `h2` 15px `--label`；正文 `--body` 14px；辅助 `--sub` 12–13px。
- 金额/指标数字一律等宽，避免跳动；中文标点全角；分类名用 `·` 全角间隔号精确匹配。

## 一致性
- 同一语义全站同色同形（tone 徽章在总览/趋势/随访三处必须一致）。
- 圆角统一 `--r`；阴影只用三档（sm/md/lg，见 body-map/validation 需要）。
- 深浅色：默认浅色；若要深色，把 `--bg/--card/--ink` 换一组即可，语义色不变。
