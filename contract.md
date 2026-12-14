# Growth Reactor · 规格契约

本文是 `workbench.html` 的行为说明。它描述**页面现在做什么**，不是建议。任何改动如果让页面偏离本文，请同步改本文与 `spec/data.json`。

机器可读版本在 `spec/data.json`：`scenarios`（5 套样板盘）、`benchmarks`（5 条赛道基准）、`masters`（12 位大师芯片，含 `delta` 与话术函数源码字符串）、`sparks`（8 套 48h 破局剧本）、`views`、`dom`（元素 id 与 `data-*` 钩子清单）。结构化数据可以用 `node spec/extract-data.mjs` 从页面重新抽取。

---

## 1. 状态模型

单个 `state` 对象，无框架、无响应式，靠 `renderAll()` 全量重绘。字段：

| 字段 | 类型 | 含义 |
|---|---|---|
| `view` | `'reactor' \| 'council' \| 'sparks'` | 当前视图，对应 `#view-<name>` 与 `.seg-btn[data-view]` |
| `coachOpen` | boolean | 四刀教练条是否展开 |
| `scenarioId` | string | 当前样板盘 id，自定义盘为 `'custom'` |
| `name` / `audience` / `outcome` | string | 生意名 / 目标客户 / 核心交付，进文案模板 |
| `model` | `saas\|course\|ecom\|platform\|b2b` | 赛道，决定查哪条 `BENCHMARKS` |
| `netType` | `single\|bilateral` | 单边产品 / 双边网络，影响关卡判定与推荐大师 |
| `pmf` | `sticky\|leaky\|untested\|mature` | PMF 状态 |
| `runway` | `short\|long` | 资金跑道，长跑道时品牌初始值取 40 |
| `margin` | number(5–99) | 毛利率 % |
| `res` | `Set<string>` | 手头资源，id 见 `HAND_RESOURCES`：`ip\|seeds\|list\|partners\|fastdev` |
| `base` | object | 初始现状基准（用户不改它，作为"调优前"对照） |
| `manualBase` | object | 用户手动滑杆的基准值，**芯片不写这里** |
| `sim` | object | `manualBase` 叠加激活芯片后的推演值，所有计算都读它 |
| `activeMasters` | `Set<string>` | 已装入的大师芯片 id |
| `history` | array | 撤销栈，上限 20 条，每条 `{manualBase, activeMasters}` |
| `selectedValve` | `'reach'\|'capture'\|'conv'\|'aov'\|'loopK'` | 解剖台当前聚焦的阀门 |
| `masterFilter` | `'recommended'\|'all'\|v_*` | 会诊桌筛选 |
| `currentSparkIdx` | number | 灵感轮盘当前序号 |
| `pinnedSparks` | `Set<string>` | 钉选的剧本，默认 `sp1,sp3,sp4` |
| `hoverMonth` | number\|null | 曲线悬停月份 |

参数对象（`base` / `manualBase` / `sim` 同形）7+1 个键：`traffic, capture, conv, aov, mult, loopK, spend, brand`。前 7 个绑滑杆，`brand` 是内部品牌资产分（0–100），只由样板盘或自定义向导设定，不暴露滑杆。

**持久化**：`localStorage['kkd_growth_reactor_v4']`，只存 `scenarioId, name, audience, outcome, model, netType, pmf, runway, margin, res[], base, manualBase, activeMasters[], pinnedSparks[]`。**不存 `sim`**——加载时用 `manualBase` + 芯片重算，保证旧存档不会带着过期的推演值复活。`sim`、`history`、`view`、`selectedValve` 每次启动都是新会话状态。

DSH 插件里，构建脚本把 `localStorage` 改写成命名空间前缀 `dsh-growth-reactor:` 的 `createScopedStorage()`，避免污染宿主站点；独立页面仍然用裸键。

---

## 2. 物理引擎 `calcPhysics(params, marginPct)`

```
paidLeads     = traffic × capture/100
paidBuyers    = paidLeads × conv/100
kSafe         = clamp(loopK, 0, 0.72)
flywheelMult  = 1 / (1 − kSafe × 0.65)
totalBuyers   = paidBuyers × flywheelMult
organicBuyers = max(0, totalBuyers − paidBuyers)
ltvRev        = aov × mult
ltgp          = ltvRev × margin/100        // 生命周期毛利润
firstGp       = aov × margin/100           // 首单毛利
monthlyRev    = totalBuyers × ltvRev
monthlyGp     = totalBuyers × ltgp
netProfit     = monthlyGp − spend
blendedCac    = spend / totalBuyers
paidCac       = spend / paidBuyers
ratio         = ltgp / blendedCac          // 投流生死比，目标 ≥ 3
sloPct        = round(firstGp / paidCac × 100)   // 首单当天回本率，目标 ≥ 100%
```

边界：`spend === 0 && totalBuyers > 0` 时 `ratio = 99` 且文案 `"∞ 零投放"`、`sloPct = 100`；分母 ≤ 0.001 时该比值退化，不抛错。

**12 个月曲线**（`months[]`，每项 `{m, paid, org, total, net, orgShare}`）：

```
brandDrift(m) = brand < 20 ? 0.974^(m−1)
                          : (1 + min(0.035, (brand−18)×0.00085))^(m−1)
mPaid         = paidBuyers × brandDrift(m)
mOrg          = (m === 1) ? paidBuyers × kSafe × 0.35 : prevBuyers × kSafe × 0.85
mTot          = mPaid + mOrg ;  prevBuyers = mTot
mNet          = mTot × ltgp − spend
yearNet       = Σ mNet
```

注意 `brand < 20` 是**衰减**项——品牌分低于 20 的盘，买量效率逐月下滑 2.6%，这才是"不积累品牌就永远在交保护费"的机制。

---

## 3. 芯片叠加 `recomputeSimFromManualAndChips(masterSet?)`

从 `manualBase` 的副本出发，按 `MASTERS` 定义顺序逐条应用，只认六个字段：

| delta 字段 | 复合方式 | 上限 |
|---|---|---|
| `trafficMult` | `traffic = round(traffic × v)` | — |
| `captureMult` | `capture = min(80, round2(capture × v))` | 80 |
| `convMult` | `conv = min(80, round2(conv × v))` | 80 |
| `aovMult` | `aov = round(aov × v)` | — |
| `multAdd` | `mult = round2(mult + v)` | — |
| `loopKAdd` | `loopK = min(0.68, round2(loopK + v))` | 0.68 |
| `brandSet` | `brand = max(brand, v)` | — |

**顺序敏感**：乘法顺序不影响结果，但 `mult`/`loopK` 的加法与上限夹紧受前序乘法影响，所以按数组顺序而非集合顺序迭代。传入 `masterSet` 时**不写回** `state.sim`（供 `previewChipImpact` 试算）；不传时写回。

**手动滑杆的回写规则**（`adjustManualKey`）：用户拖 `traffic|capture|conv|aov` 时，按当前 `sim/manualBase` 的芯片系数**反解** `manualBase[key] = target / chipFactor`，保证已装芯片不被滑杆抹掉；`mult|loopK|spend` 走加法反解 `manualBase[key] = target − chipAdd`。

---

## 4. 诊断 `detectStageAndValves()`

**五阀门**：`reach`（触达引力）、`capture`（诱饵进池）、`conv`（首单成交）、`aov`（阶梯与自清偿）、`loopK`（绿弧线飞轮）。每个阀门给出 `healthPct`、`humanWhy`、关联大师 `docs`、以及"把这个阀门提升一档能多赚多少"的 `gain12m`：

- reach：`traffic × 1.3` 后的 `yearNet` 增量，`weight = traffic < bench.traffic×0.6 ? 1.25 : 0.78`
- capture：`capture × 1.35`，阈值 `bench.capture×0.85`，权重 1.52 / 0.85
- conv：`conv × 1.35`，阈值 `bench.conv×0.85`，权重 1.46 / 0.90
- aov：`aov×1.25` 且 `mult+0.25`，`sloPct<95 || mult<1.35` 时权重 1.42，否则 0.88
- loopK：`loopK+0.14`，阈值 `bench.loopK×0.7`，权重 1.34 / 0.86

**头号限流阀 = `argmax(gain12m × weight)`**。这不是"最差的阀门"，而是"现在改它最值钱"的阀门——两者会分歧，这是设计意图。

**四级关卡**（判定顺序自上而下，先命中先返回）：

| 关卡 | 条件 | 推荐大师 |
|---|---|---|
| LV.1 破壳关 | `pmf ∈ {untested, leaky}` 或 `totalBuyers < 4` 或（`bilateral` 且 `totalBuyers < 25`） | 单边 `christensen, ellis, dib, hormozi`；双边 `chen, christensen, ellis, hormozi` |
| LV.2 铸剑关 | `ratio < 3` 或 `sloPct < 95` | `dib, hormozi, brunson, kennedy` |
| LV.3 倍增关 | `pmf !== mature` 且 `monthlyRev < 280000` | `abraham, probst, ellis, burgess` |
| LV.4 王座关 | 其余 | `sharp, binet, probst, abraham` |

---

## 5. 三视图

### reactor 推演台
`#coachSection` 四刀教练条 → 五阀门选择卡 `#valveTabsGrid` → 粒子反应堆 `#reactorCanvas`（2D canvas，rAF 循环，`resizeCanvas()` 跟随容器）→ 7 条滑杆 `#fadersContainer`（按 `${scenarioId}_${base.traffic}_${base.aov}` 缓存 `dataset.boundKey`，不匹配才重建 DOM）→ 解剖台 `#valveInspectorBox` → 12 个月曲线 `#chartContainer` → 遥测 `#telemetryCard` → 张力罗盘 `#tensionCompassGrid`。

四刀顺序与完成判据：`c1` 装满 `dib`；`c2` 装 `hormozi` 且 `brunson`；`c3` 装 `abraham` 且 `probst`；`c4` 打开录入向导（无完成态）。每刀都是 `pushHistory()` → 批量 `activeMasters.add()` → `recomputeSimFromManualAndChips()` → `saveToLocal()` → `renderAll()`，即**可撤销**。

### council 会诊桌
12 张大师卡，按 `masterFilter` 过滤（`recommended` 用当前关卡的推荐 id）。卡片显示 `askFn(state)` 质询语与 `playFn(state)` 处方，按钮切换芯片，点击前用 `previewChipImpact` 显示预计月净利变化。`toggleMasterModule` 全程 `pushHistory()` + toast 报增量。

### sparks 灵感轮盘
从 `SPARK_RECIPES` 按 `sparkZoneSelect` 的 zone 过滤成池，`btnSpinSpark` / `btnPrevSpark` 在池内前后移动，`#sparkOutputCard` 渲染 `title / twist / hookFn(state) / step48h / metric`，`btnCopyHookText` 复制话术，`btnPinSpark` 钉选进蓝图。

---

## 6. 抽屉与导出

**录入向导** `#profileDrawer`：`btnFillIndustryAvg` 按 `model` 取 `BENCHMARKS`，把 `capture×0.55`、`conv×0.65`、`aov`、`spend`、`margin` 填成起步值，`mult` 固定 1.1、`loopK` 固定 0.05。`btnApplyProfile` 提交后 `scenarioId = 'custom'`，`brand = runway==='long' ? 40 : 25`，清空 `activeMasters` 与 `history`，并**自动把 `selectedValve` 设为新的头号限流阀**。

**作战蓝图** `#blueprintDrawer`：`buildBlueprintMarkdown()` 产出 Markdown，含四段——标题与目标、账本前后对照（`base` vs `sim`，含 12 个月累计净利与生死比/回本率）、已装芯片的 `playFn`、钉选剧本的 `hookFn` + `step48h` + `metric`。`btnCopyBlueprintMd` 走 `navigator.clipboard.writeText`。

---

## 7. 交互约定

- **所有破坏性操作都进撤销栈**：滑杆拖动在 `mousedown`/`touchstart` 时压栈一次（拖动过程中不重复压栈），数字框 `change`、± 微调、装/卸芯片、四刀、重置基线各自压栈一次。`btnUndoSim` 在栈空时 `disabled`。
- **主题**：`document.documentElement[data-theme]` 在 `light`/`dark` 间切换，然后 `window.dispatchEvent(new Event('themechange'))`。插件里改为写 `.gr-root` 自身的 `data-theme` 并跟随宿主 `theme` 服务。
- **音效**：`playClick(kind)` 用 WebAudio 合成了几个短音（`tap`/`equip`/`spin`），`btnSoundToggle` 总开关。插件里在面板卸载时 `audioCtx.close()`，否则切视图会泄漏 AudioContext。
- **Toast**：`showToast(msg)` 单例，`#toastEl`，自动消失。
- **遮罩点击关闭**：`profileDrawer` 与 `blueprintDrawer` 监听自身 `click`，`e.target === el` 时加 `is-hidden`。

---

## 8. 不变量（改动必须保住）

1. **单文件**：没有 `<link>`、`<script src>`、`@import`、`http(s)://`。要加依赖就内联。
2. **`base` 永不被写**，除非换样板盘或提交向导。它是"调优前"的唯一真值。
3. **芯片只改 `sim`，不改 `manualBase`**。滑杆只改 `manualBase`，再由芯片推导 `sim`。破坏这条，撤销栈与前后对比会立刻失真。
4. **`sim` 不入存档**，加载时重算。
5. **`calcPhysics` 是纯函数**，不得读 `state`。所有诊断都靠传入不同 `params` 做反事实试算。
6. **文案函数只读不写**：`askFn` / `playFn` / `hookFn` 接收 `state`，返回字符串，不得有副作用。
7. 12 位大师的 `delta` 与 `filterTag` 是编排层（四刀、关卡推荐）依赖的契约，改数值要同时复核 `recomputeSimFromManualAndChips` 的上限夹紧。
