---
name: health-dashboard-builder
description: 把普通人多年的体检报告（血常规/血脂/肝肾功能/甲状腺/肿瘤标志物/影像随访等）和可穿戴数据，生成一份自包含、离线可开的交互式《个人健康看板》单文件 HTML——含总览（健康三环+12 身体支柱+可放大聚光灯人体图）、指标趋势（分组切换卡+正常带+达标判定）、随访发现（结节/息肉类影像追踪）、生活方式（体重曲线+体成分+建议）、苹果 iOS 风设计系统与全套入场/图表动效。当用户说"把体检报告做成看板/健康看板/健康档案网页/可视化我的体检结果/追踪指标趋势"，或上传体检报告 PDF/图片/结构化数据并要求出网页时使用。不用于：疾病诊断或替代医生意见（本看板只做信息整理与趋势呈现）、企业 HR 体检报表、单次数值的简单问答。
version: 1.0.0
---

# 体检数据 → 个人健康看板（Health Dashboard Builder）

把「多年体检报告 + 日常穿戴数据」变成一份能和自己对话的健康全景看板。五大段位，每段有验收标准：

```
体检报告(PDF/图片/表格) + 可穿戴导出(体重秤/手环)
   │ ① 结构化：指标逐年提取 → data.json        → references/data-model.md
   ▼
   │ ② 口径：达标判定/趋势叙事/随访分组        → references/content-rules.md
   ▼
健康看板.html（自包含单文件，人体图+动效全内联）→ references/architecture.md
   │ ③ 生成：templates/build_dashboard.py + assets/  │ 版式令牌 → references/design-tokens.md
   ▼   │ 人体图实现 → references/body-map.md          │ 动效   → references/animations.md
   │ ④ 验证：4 道闸门（含切换卡/人体图点击断言）→ references/validation.md
   ▼
   ⑤ 交付：本地双击 / 静态站点原子覆盖          → 见本文件 §交付
```

## 何时使用
- 用户有多次体检报告（尤其 3 年以上，能画趋势）或结构化指标数据，想要「看板 / 网页 / 健康档案可视化」。
- 用户已有 `data.json`，要求「重新生成 / 并入新一年体检 / 刷新看板」。
- 不适用：只拿一份报告问「这个指标什么意思」——直接读报告回答；需要诊断建议——提示就医。

## 开始前必须向用户确认
1. **数据范围**：哪些年份、哪些报告（年度体检/专项筛查/影像随访）；缺年份的指标按 `null` 断点处理，不许连直线。
2. **参考区间来源**：一律以**用户报告单上印的参考区间**为准（不同医院不同），本技能给的 band/opt 只是默认模板。
3. **随访项清单**：结节/息肉/血管瘤等需要「持续观察」的影像发现，逐个和用户确认最近一次结果与医嘱复查间隔。
4. **隐私口径**：看板含真实姓名、年龄、疾病史——文件即全部明文。是否脱敏（昵称化）、放哪里、给谁看，先问清。
5. **免责声明**：基因/风险类内容必须保留「先天倾向 ≠ 诊断」声明（content-rules §6）。

## 工作流（按序）

### ① 结构化 → data.json
读 `references/data-model.md` 的 schema。提取要点：
- 每个指标一条 `{id,title,unit,band,opt,data:{时间:值}}`，时间键用 `"2019"` 或 `"2026-11"`（年内多次用 `YYYY-MM`）。
- 影像随访一条 `{title,status,pri,last,num:[[时间,数值]],w,r,a}`（w/r/a=是什么/风险/行动 三段式解读）。
- 身体支柱 12 个（心血管/代谢/肝胆/甲状腺/肺/胃肠/泌尿/血液/肿瘤筛查/骨骼/眼口/疫苗家族史），每个 `{n,icon,tone,status,gap,next[]}`。
- 拿不准的值标 `null` 并在 `gap` 字段写明「缺什么数据」，**不许编数**。

### ② 判定与叙事口径
- 达标状态机（content-rules §1）：`>band.hi→偏高`、`<band.lo→偏低`、区间内→`达标`，达标且有 opt 区间再分 `已达最佳 / 可更优`。
- 每次刷新打印「↑/↓/→ N 较上次」。
- 语气：教练式、不焦虑；异常项给「下一步动作」而不是红字恐吓。

### ③ 生成看板
```bash
python3 templates/build_dashboard.py --data mydata.json --out 健康看板.html
```
- 生成器已实现：分段导航 6 视图、总览（三环+支柱卡+人体图+行动清单）、指标趋势（分组切换卡+正常带图）、随访发现（分组卡+数值小图）、生活方式（体重面积图+体成分+建议）、基因/报告占位。
- **人体图与动效是核心卖点，必须保留**：实现规格见 `references/body-map.md`（聚光灯 mask + 2.4× 缩放 + 系统图层）与 `references/animations.md`（7 组 keyframes 的用途矩阵）；素材在 `assets/`（通用解剖插画，构建时 base64 内联）。
- 版式按 `references/design-tokens.md`，缺模块即不合格。

### ④ 发布前验证（4 道闸门，全 0 才交付）
按 `references/validation.md`：JS 语法 → 作用域扫描 → **真实浏览器逐模块断言**（重点：切换卡点击后数值必须变、人体图热点点击后必须 zoom、控制台零报错）→ 隐私扫描。历史教训：视图初始化漏绑 `bindSwitch()` 会导致整页切换卡失灵且肉眼看不出来——断言必须真点击。

### ⑤ 交付 / 刷新
- 默认交付本地单文件 HTML（双击即开）。
- 部署到静态服务器/NAS docker web：先备份、原子覆盖同名 `index.html`、`chmod 644`、回读字节校验；目录不存在不自动建。
- 并入新一年体检 = 更新 `data.json` → 重新生成 → 重跑闸门 → 覆盖同一文件（链接不变）。

## 硬性约束
- **完全自包含**：数据、CSS、JS、人体图 webp 全部 base64 内联，无 CDN/外链，离线照常渲染。
- **不做医疗建议**：所有解读文案是「指标科普 + 生活建议」，异常项一律引导「按医嘱复查」，禁止出现诊断口吻。
- **数字可追溯**：每个显示值都能在 `data.json` 找到出处；报告里没有的年份显示断点。

## 辅助文件索引
| 文件 | 内容 |
|---|---|
| `references/data-model.md` | data.json 完整 schema（person/trends/imaging/pillars/actions/life/specials/monChart…） |
| `references/architecture.md` | 6 视图信息架构、模块清单、VIEWMETA 初始化绑定模式与已知坑 |
| `references/body-map.md` | 人体图实现规格：spotlight mask、PILL_POS 坐标、zoom 数学、系统图层 |
| `references/animations.md` | 7 组 keyframes 定义、用途矩阵、reduced-motion 降级 |
| `references/design-tokens.md` | iOS 风令牌、卡片/导航/徽章样式、响应式断点 |
| `references/content-rules.md` | 达标状态机、三段式解读、叙事语气、免责声明、脱敏 |
| `references/validation.md` | 4 道闸门 + 逐模块断言清单（含切换卡/人体图点击） |
| `assets/` | body.webp 人体底图 + sys{1,7,8,9,11}.webp 系统图层（通用解剖插画） |
| `templates/build_dashboard.py` | data.json → 自包含看板 生成器（可直接运行） |
| `templates/data.sample.json` | 全虚构示例数据（跑通链路用） |

## 交付前自检
1. 每个数值可追溯到用户报告原文；2. 切换卡/人体图/视图导航有真实点击断言；3. 动效在 reduced-motion 下降级；4. 隐私扫描 0 未确认命中；5. 免责声明在位；6. 报告时区分「数据已录入 / 看板已生成 / 已通过验证 / 已部署生效」。
