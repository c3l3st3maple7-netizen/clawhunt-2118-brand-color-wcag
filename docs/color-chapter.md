# 《会员空间平台 · 品牌规范》色彩章节（S6-BRAND-002 修订版）

> 本文件是品牌规范「色彩」章节的修订全文，对应工单 S6-BRAND-002。
> 同目录 `tokens/color.tokens.json` 是 W3C Design Tokens 格式的机器可读版本，
> `out/contrast-matrix.csv` 是逐格实测的对比度数据，`docs/revision-diff.md` 是修订前后对照表。
> 文中所有对比值均按 WCAG 2.1 相对亮度公式实算（向下取两位小数），可用 `scripts/build_all.py` 复算。

## 1. 适用范围与本次修订摘要

适用对象：会员数据后台与 CRM、知识库与 SOP 工作台、资源对接、招商工作台、会员小程序、官网、管理控制台，
以及活动海报与驾驶舱大屏的静态物料。色彩只通过 token 引用，界面代码中不出现裸 HEX。

本次修订共 17 项，覆盖 S6-BRAND-001 偏差清单中的 16 条记录。核心结论：

- 对比度矩阵共 225 格（15 个文字色 × 15 种表面），其中 **108 格可用于正文**，22 格仅限大字与图标，95 格禁用。
- 禁用格中 14 格属于「对比值即使达标也不允许」的语义禁令，其余 81 格为对比不足；两种原因在 5.2 节分列。
- 数据可视化分类色板 12 色，在正常视觉、红色盲、绿色盲三种视角下相邻色最小 ΔE00 为 **24.8**（浅色底）/ **10.2**（深色底），判定阈值 10。
- 「任意两色」的更强保证按色板分别成立：浅色底前 **8** 个系列、深色底前 **6** 个系列，两两 ΔE00 都不低于 10；超出的系列只保证相邻可分辨，必须配合直接标注（见 7.1）。
- 新增深色背景专用配色与连续色阶，填补驾驶舱大屏与热力图的用色空白。

### 1.1 修订项与偏差记录对应关系

| # | 修订项 | 修订前主值 | 修订后主值 | 偏差记录编号 |
|---|---|---|---|---|
| 1 | 主色重定 | #1F6FC4 | #12539E | BRAND6-DEV-CLR-001 |
| 2 | 新增主色按下态 | — | #0B3B78 | BRAND6-DEV-CLR-001 |
| 3 | 新增主色浅底 | — | #E8F0FA | BRAND6-DEV-CLR-001 |
| 4 | 辅助色重定 | #13A08B | #0F7B6C | BRAND6-DEV-CLR-002 |
| 5 | 新增辅助色浅底 | — | #E9F5F2 | BRAND6-DEV-CLR-011 |
| 6 | 新增强调色 | — | #B34A15 | BRAND6-DEV-CLR-001 |
| 7 | 中性色阶 7 档 → 11 档，并新增可见边界色 | #EDEFF2 | #74808D | BRAND6-DEV-CLR-003 |
| 8 | 二级文字重定 | #7C8894 | #55616E | BRAND6-DEV-CLR-004 |
| 9 | 新增三级文字并限定范围 | — | #6B7684 | BRAND6-DEV-CLR-005 |
| 10 | 禁用文字重定并禁止正文使用 | #B9C2CC | #9AA5B1 | BRAND6-DEV-CLR-006 |
| 11 | 功能色四色重定 | #2E9E5B | #157347 | BRAND6-DEV-CLR-007、BRAND6-DEV-CLR-008、BRAND6-DEV-CLR-009、BRAND6-DEV-CLR-010 |
| 12 | 新增功能色浅底 4 种 | — | #E7F4EC | BRAND6-DEV-CLR-011 |
| 13 | 新增链接与已访问链接色 | #131A22 | #0B4C93 | BRAND6-DEV-CLR-016 |
| 14 | 数据可视化分类色板 6 色 → 12 色 | — | — | BRAND6-DEV-CLR-012 |
| 15 | 新增连续色阶 7 档 | — | #EAF1F9 | BRAND6-DEV-CLR-013 |
| 16 | 新增深色底配色 | — | #131A22 | BRAND6-DEV-CLR-014 |
| 17 | 新增焦点环色 | #1F6FC4 | #0F5FC0 | BRAND6-DEV-CLR-015 |

完整的前后值、理由与受影响页面见第 8 节与 `docs/revision-diff.md`。

## 2. Token 体系与命名规则

命名三段式：`color.<角色>.<名称>`，角色固定为 `brand`、`neutral`、`text`、`functional`、`surface`、`border`、`chart` 七类。

- 数字档位（如 `color.neutral.600`）只表示层级，不表示固定色值；换色时档位不动、值动。
- 组件层只允许引用语义 token（如 `color.text.secondary`），禁止直接引用 `color.neutral.600`，
  这样整体换色时不必改组件。
- 深浅两套表面的同义 token 用 `inverse` 前缀区分（`color.text.primary` / `color.text.inverse-primary`）。
- 数据可视化 token 统一放在 `color.chart.*`，深色底用 `-dark` 后缀，禁止把浅色板直接放到深底上。

token JSON 采用 DTCG 格式（`$type: "color"`、`$value: "#RRGGBB"`），Style Dictionary v4 可直接构建：

```sh
npx style-dictionary build --config style-dictionary.config.json
# 产出 build/css/colors.css：--color-brand-primary: #12539e; …（token 路径 color.brand.primary 一一对应）
```

## 3. 基础色

### 3.1 主色与辅助色

#### brand

| 色值 | RGB | token | 用途 |
|---|---|---|---|
| `#12539E` | rgb(18, 83, 158) | `color.brand.primary` | 主色。标志、主按钮、选中态、正文链接下划线 |
| `#0B3B78` | rgb(11, 59, 120) | `color.brand.primary-strong` | 主色按下/悬停态，深色强调 |
| `#E8F0FA` | rgb(232, 240, 250) | `color.brand.primary-soft` | 选中行与标签的浅底、信息徽标背景 |
| `#0F7B6C` | rgb(15, 123, 108) | `color.brand.secondary` | 辅助色。次级按钮、完成指标、次要用色 |
| `#E9F5F2` | rgb(233, 245, 242) | `color.brand.secondary-soft` | 辅助色的浅底（徽标底色，上面放辅助色文字仍达 AA 正文） |
| `#B34A15` | rgb(179, 74, 21) | `color.brand.accent` | 强调色。仅用于「新」标记与活动，不做大色块底 |
| `#FBEADF` | rgb(251, 234, 223) | `color.brand.accent-soft` | 强调色的浅底（「新」标记底色） |

主色 `#12539E` 同时承担「按钮底色 + 正文链接」两种角色：
白字压在主色上为 7.61:1，主色文字压在 canvas 上为 7.61:1，两者都过 AA 正文。
辅助色 `#0F7B6C` 白字对比 5.15:1，压在浅底 `secondary-soft` 上为 4.62:1，两处都过 AA 正文。
强调色 `#B34A15` 白字对比 5.37:1，压在 `accent-soft` 上为 4.59:1，也都过 AA；但强调色仍只做线条、图标与「新」标记，不做大面积实心底——这是视觉重量规则，不是对比度妥协。
「新」标记的实心底版本用 `accent-soft` 底 + 强调色文字，不用强调色实心底压白字。

### 3.2 中性色阶

#### neutral（11 档）

| 色值 | RGB | token | 用途 |
|---|---|---|---|
| `#FFFFFF` | rgb(255, 255, 255) | `color.neutral.0` | 最高层表面（卡片、弹窗正文） |
| `#F7F9FB` | rgb(247, 249, 251) | `color.neutral.50` | 页面底色、区块浅底 |
| `#EEF1F5` | rgb(238, 241, 245) | `color.neutral.100` | 表头、分隔区块底色 |
| `#DCE2E9` | rgb(220, 226, 233) | `color.neutral.200` | 分隔线、表格边线 |
| `#C2CBD5` | rgb(194, 203, 213) | `color.neutral.300` | 输入框默认边框 |
| `#9AA5B1` | rgb(154, 165, 177) | `color.neutral.400` | 禁用态图标与文字 |
| `#74808D` | rgb(116, 128, 141) | `color.neutral.500` | 三级文字、图注 |
| `#55616E` | rgb(85, 97, 110) | `color.neutral.600` | 二级文字 |
| `#3C4753` | rgb(60, 71, 83) | `color.neutral.700` | 深色底上的次级区块与描边（不作正文色，正文用 text.inverse-*） |
| `#262F3A` | rgb(38, 47, 58) | `color.neutral.800` | 深色表面（侧边栏） |
| `#131A22` | rgb(19, 26, 34) | `color.neutral.900` | 一级文字、深色画布 |

相邻档亮度差 ΔL 最小 0.018、最大 0.220；分隔线 200 只作装饰（1.30:1），输入框边框 300 需配文字标签；必须独立可见的边界（状态、选中、图形轮廓）用 `border.strong`（4.02:1）。

### 3.3 表面与边框

#### surface

| 色值 | RGB | token | 用途 |
|---|---|---|---|
| `#FFFFFF` | rgb(255, 255, 255) | `color.surface.canvas` | 页面默认底色 |
| `#F7F9FB` | rgb(247, 249, 251) | `color.surface.subtle` | 区块底色、卡片内分区 |
| `#EEF1F5` | rgb(238, 241, 245) | `color.surface.muted` | 表头、禁用区域 |
| `#12539E` | rgb(18, 83, 158) | `color.surface.brand` | 品牌区块底色（CTA 横幅、登录页右栏） |
| `#E8F0FA` | rgb(232, 240, 250) | `color.surface.brand-soft` | 品牌区块浅底 |
| `#131A22` | rgb(19, 26, 34) | `color.surface.inverse` | 深色底（侧边栏、驾驶舱页头） |
| `#1E2732` | rgb(30, 39, 50) | `color.surface.inverse-raised` | 深色底上的卡片 |
| `#131A22` | rgb(19, 26, 34) | `color.surface.overlay` | 弹窗后的遮罩层（60% 不透明） |

#### border

| 色值 | RGB | token | 用途 |
|---|---|---|---|
| `#DCE2E9` | rgb(220, 226, 233) | `color.border.subtle` | 表格与卡片内部分隔线 |
| `#C2CBD5` | rgb(194, 203, 213) | `color.border.default` | 输入框默认边框 |
| `#74808D` | rgb(116, 128, 141) | `color.border.strong` | 强调边框、图形边界（满足 3:1） |
| `#12539E` | rgb(18, 83, 158) | `color.border.brand` | 输入框选中边框 |
| `#B3261E` | rgb(179, 38, 30) | `color.border.error` | 错误输入框边框 |
| `#0F5FC0` | rgb(15, 95, 192) | `color.border.focus` | 键盘焦点环（2px 外描边） |
| `#2C3744` | rgb(44, 55, 68) | `color.border.inverse` | 深色表面上的分隔线 |
| `#55616E` | rgb(85, 97, 110) | `color.border.inverse-strong` | 深色表面上的输入边框（满足 3:1） |

非文字元素（图标、输入边框、图表坐标轴）按 WCAG 2.1 1.4.11 判 3:1：`color.border.strong` 在 canvas 上 4.02:1，`color.border.default` 为 1.64:1（未达 3:1，只能做“有额外文字或图标说明”的分组框，不能单独承担状态表达）。

## 4. 文字色与功能色

#### text

| 色值 | RGB | token | 用途 |
|---|---|---|---|
| `#131A22` | rgb(19, 26, 34) | `color.text.primary` | 正文与标题默认色，仅用于浅色表面 |
| `#55616E` | rgb(85, 97, 110) | `color.text.secondary` | 补充说明、表格次要信息 |
| `#6B7684` | rgb(107, 118, 132) | `color.text.tertiary` | 图注与时间戳，仅在 canvas 上使用（浅底上降为仅大字） |
| `#9AA5B1` | rgb(154, 165, 177) | `color.text.disabled` | 禁用文字，禁止用作正文 |
| `#F7F9FB` | rgb(247, 249, 251) | `color.text.inverse-primary` | 深色表面上的正文 |
| `#C2CBD5` | rgb(194, 203, 213) | `color.text.inverse-secondary` | 深色表面上的补充说明 |
| `#0B4C93` | rgb(11, 76, 147) | `color.text.link` | 正文内链接 |
| `#5B3A8E` | rgb(91, 58, 142) | `color.text.link-visited` | 已访问链接 |
| `#FFFFFF` | rgb(255, 255, 255) | `color.text.on-brand` | brand.primary 底上的文字 |

#### functional

| 色值 | RGB | token | 用途 |
|---|---|---|---|
| `#157347` | rgb(21, 115, 71) | `color.functional.success` | 成功状态文字与图标 |
| `#E7F4EC` | rgb(231, 244, 236) | `color.functional.success-soft` | 成功徽标与提示条背景 |
| `#8A5300` | rgb(138, 83, 0) | `color.functional.warning` | 警告状态文字与图标 |
| `#FDF1DC` | rgb(253, 241, 220) | `color.functional.warning-soft` | 警告徽标与提示条背景 |
| `#B3261E` | rgb(179, 38, 30) | `color.functional.error` | 错误状态文字、图标与边框 |
| `#FBE9E7` | rgb(251, 233, 231) | `color.functional.error-soft` | 错误徽标与提示条背景 |
| `#12539E` | rgb(18, 83, 158) | `color.functional.info` | 信息状态文字与图标（与主色同值） |
| `#E8F0FA` | rgb(232, 240, 250) | `color.functional.info-soft` | 信息徽标与提示条背景 |

状态文字与它的浅底必须成对使用，实测如下（正文 4.5:1、大字与图标 3:1）：

| 状态 | 文字 token | 底色 token | 对比值 | 结论 |
|---|---|---|---|---|
| 成功 | `functional.success` | `functional.success-soft` | 5.18:1 | 正文可用 |
| 警告 | `functional.warning` | `functional.warning-soft` | 5.66:1 | 正文可用 |
| 错误 | `functional.error` | `functional.error-soft` | 5.57:1 | 正文可用 |
| 信息 | `functional.info` | `functional.info-soft` | 6.62:1 | 正文可用 |

图标与边框（非文字）同样按 3:1 判定；`color.border.strong` 在 canvas 上为 4.02:1，可用于必须有可见边界的图形。

## 5. 对比度矩阵

下表覆盖全部文字色 × 全部实际使用表面的组合，每格为实测对比值（向下取两位）。表面列里既有页面底色，也有徽标浅底（`success-soft` 等）与品牌区块底色；弹窗遮罩 `surface.overlay` 只是半透明遮罩，其上不放文字，故不列为表面。

| 文字 \ 表面 | `surface.canvas` | `surface.subtle` | `surface.muted` | `surface.brand-soft` | `brand.secondary-soft` | `brand.accent-soft` | `functional.success-soft` | `functional.warning-soft` | `functional.error-soft` | `functional.info-soft` | `brand.primary` | `brand.secondary` | `brand.accent` | `surface.inverse` | `surface.inverse-raised` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `text.primary` #131A22 | ✓ 17.52 | ✓ 16.60 | ✓ 15.46 | ✓ 15.24 | ✓ 15.69 | ✓ 14.96 | ✓ 15.47 | ✓ 15.67 | ✓ 14.94 | ✓ 15.24 | ✕ 2.30 | △ 3.39 | △ 3.25 | ✕ 1.00 | ✕ 1.16 |
| `text.secondary` #55616E | ✓ 6.32 | ✓ 5.99 | ✓ 5.58 | ✓ 5.50 | ✓ 5.66 | ✓ 5.40 | ✓ 5.58 | ✓ 5.65 | ✓ 5.39 | ✓ 5.50 | ✕ 1.20 | ✕ 1.22 | ✕ 1.17 | ✕ 2.77 | ✕ 2.38 |
| `text.tertiary` #6B7684 | ✓ 4.61 | △ 4.37 | △ 4.07 | △ 4.01 | △ 4.13 | △ 3.94 | △ 4.07 | △ 4.13 | △ 3.93 | △ 4.01 | ✕ 1.65 | ✕ 1.11 | ✕ 1.16 | △ 3.79 | △ 3.26 |
| `text.disabled` #9AA5B1 | ✕ 2.50 | ✕ 2.37 | ✕ 2.20 | ✕ 2.17 | ✕ 2.24 | ✕ 2.13 | ✕ 2.21 | ✕ 2.23 | ✕ 2.13 | ✕ 2.17 | △ 3.04 | ✕ 2.06 | ✕ 2.14 | ✕ 7.00 | ✕ 6.03 |
| `text.link` #0B4C93 | ✓ 8.50 | ✓ 8.05 | ✓ 7.50 | ✓ 7.40 | ✓ 7.61 | ✓ 7.26 | ✓ 7.51 | ✓ 7.61 | ✓ 7.25 | ✓ 7.40 | ✕ 1.11 | ✕ 1.64 | ✕ 1.58 | ✕ 2.06 | ✕ 1.77 |
| `text.link-visited` #5B3A8E | ✓ 8.60 | ✓ 8.15 | ✓ 7.59 | ✓ 7.48 | ✓ 7.70 | ✓ 7.34 | ✓ 7.60 | ✓ 7.69 | ✓ 7.33 | ✓ 7.48 | ✕ 1.12 | ✕ 1.66 | ✕ 1.60 | ✕ 2.03 | ✕ 1.75 |
| `functional.success` #157347 | ✓ 5.87 | ✓ 5.56 | ✓ 5.18 | ✓ 5.11 | ✓ 5.26 | ✓ 5.01 | ✓ 5.18 | ✓ 5.25 | ✕ 5.00 | ✓ 5.11 | ✕ 1.29 | ✕ 1.13 | ✕ 1.09 | ✕ 2.98 | ✕ 2.56 |
| `functional.warning` #8A5300 | ✓ 6.32 | ✓ 5.99 | ✓ 5.58 | ✓ 5.50 | ✓ 5.66 | ✓ 5.40 | ✓ 5.59 | ✓ 5.66 | ✓ 5.39 | ✓ 5.50 | ✕ 1.20 | ✕ 1.22 | ✕ 1.17 | ✕ 2.76 | ✕ 2.38 |
| `functional.error` #B3261E | ✓ 6.53 | ✓ 6.19 | ✓ 5.76 | ✓ 5.68 | ✓ 5.85 | ✓ 5.58 | ✕ 5.77 | ✓ 5.84 | ✓ 5.57 | ✓ 5.68 | ✕ 1.16 | ✕ 1.26 | ✕ 1.21 | ✕ 2.68 | ✕ 2.30 |
| `functional.info` #12539E | ✓ 7.61 | ✓ 7.21 | ✓ 6.72 | ✓ 6.62 | ✓ 6.82 | ✓ 6.50 | ✓ 6.72 | ✓ 6.81 | ✓ 6.49 | ✓ 6.62 | ✕ 1.00 | ✕ 1.47 | ✕ 1.41 | ✕ 2.30 | ✕ 1.98 |
| `brand.secondary` #0F7B6C | ✓ 5.15 | ✓ 4.88 | ✓ 4.55 | △ 4.49 | ✓ 4.62 | △ 4.40 | ✓ 4.55 | ✓ 4.61 | △ 4.40 | △ 4.49 | ✕ 1.47 | ✕ 1.00 | ✕ 1.04 | △ 3.39 | ✕ 2.92 |
| `brand.accent` #B34A15 | ✓ 5.37 | ✓ 5.09 | ✓ 4.74 | ✓ 4.67 | ✓ 4.81 | ✓ 4.59 | ✓ 4.74 | ✓ 4.80 | ✓ 4.58 | ✓ 4.67 | ✕ 1.41 | ✕ 1.04 | ✕ 1.00 | △ 3.25 | ✕ 2.80 |
| `text.on-brand` #FFFFFF | ✕ 1.00 | ✕ 1.05 | ✕ 1.13 | ✕ 1.14 | ✕ 1.11 | ✕ 1.17 | ✕ 1.13 | ✕ 1.11 | ✕ 1.17 | ✕ 1.14 | ✓ 7.61 | ✓ 5.15 | ✓ 5.37 | ✓ 17.52 | ✓ 15.09 |
| `text.inverse-primary` #F7F9FB | ✕ 1.05 | ✕ 1.00 | ✕ 1.07 | ✕ 1.08 | ✕ 1.05 | ✕ 1.10 | ✕ 1.07 | ✕ 1.05 | ✕ 1.11 | ✕ 1.08 | ✓ 7.21 | ✓ 4.88 | ✓ 5.09 | ✓ 16.60 | ✓ 14.30 |
| `text.inverse-secondary` #C2CBD5 | ✕ 1.64 | ✕ 1.55 | ✕ 1.44 | ✕ 1.42 | ✕ 1.46 | ✕ 1.40 | ✕ 1.44 | ✕ 1.46 | ✕ 1.39 | ✕ 1.42 | ✓ 4.64 | △ 3.14 | △ 3.27 | ✓ 10.67 | ✓ 9.19 |

图例：✓ 正文可用（≥4.5:1）· △ 仅限大字（≥18.66px 粗体或 ≥24px）与图标（≥3:1）· ✕ 禁用。

### 5.1 每种表面的正文用色白名单

- `surface.canvas`: `text.primary`、`text.secondary`、`text.tertiary`、`text.link`、`text.link-visited`、`functional.success`、`functional.warning`、`functional.error`、`functional.info`、`brand.secondary`、`brand.accent`
- `surface.subtle`: `text.primary`、`text.secondary`、`text.link`、`text.link-visited`、`functional.success`、`functional.warning`、`functional.error`、`functional.info`、`brand.secondary`、`brand.accent`
- `surface.muted`: `text.primary`、`text.secondary`、`text.link`、`text.link-visited`、`functional.success`、`functional.warning`、`functional.error`、`functional.info`、`brand.secondary`、`brand.accent`
- `surface.brand-soft`: `text.primary`、`text.secondary`、`text.link`、`text.link-visited`、`functional.success`、`functional.warning`、`functional.error`、`functional.info`、`brand.accent`
- `brand.secondary-soft`: `text.primary`、`text.secondary`、`text.link`、`text.link-visited`、`functional.success`、`functional.warning`、`functional.error`、`functional.info`、`brand.secondary`、`brand.accent`
- `brand.accent-soft`: `text.primary`、`text.secondary`、`text.link`、`text.link-visited`、`functional.success`、`functional.warning`、`functional.error`、`functional.info`、`brand.accent`
- `functional.success-soft`: `text.primary`、`text.secondary`、`text.link`、`text.link-visited`、`functional.success`、`functional.warning`、`functional.info`、`brand.secondary`、`brand.accent`
- `functional.warning-soft`: `text.primary`、`text.secondary`、`text.link`、`text.link-visited`、`functional.success`、`functional.warning`、`functional.error`、`functional.info`、`brand.secondary`、`brand.accent`
- `functional.error-soft`: `text.primary`、`text.secondary`、`text.link`、`text.link-visited`、`functional.warning`、`functional.error`、`functional.info`、`brand.accent`
- `functional.info-soft`: `text.primary`、`text.secondary`、`text.link`、`text.link-visited`、`functional.success`、`functional.warning`、`functional.error`、`functional.info`、`brand.accent`
- `brand.primary`: `text.on-brand`、`text.inverse-primary`、`text.inverse-secondary`
- `brand.secondary`: `text.on-brand`、`text.inverse-primary`
- `brand.accent`: `text.on-brand`、`text.inverse-primary`
- `surface.inverse`: `text.on-brand`、`text.inverse-primary`、`text.inverse-secondary`
- `surface.inverse-raised`: `text.on-brand`、`text.inverse-primary`、`text.inverse-secondary`

### 5.2 明确禁止的组合

| 文字 token | 表面 token | 实测值 | 类别 | 禁止理由 |
|---|---|---|---|---|
| `text.primary` | `brand.primary` | 2.30:1 | 对比不足 | 低于 3.0:1 |
| `text.primary` | `surface.inverse` | 1.00:1 | 对比不足 | 低于 3.0:1 |
| `text.primary` | `surface.inverse-raised` | 1.16:1 | 对比不足 | 低于 3.0:1 |
| `text.secondary` | `brand.primary` | 1.20:1 | 对比不足 | 低于 3.0:1 |
| `text.secondary` | `brand.secondary` | 1.22:1 | 对比不足 | 低于 3.0:1 |
| `text.secondary` | `brand.accent` | 1.17:1 | 对比不足 | 低于 3.0:1 |
| `text.secondary` | `surface.inverse` | 2.77:1 | 对比不足 | 低于 3.0:1 |
| `text.secondary` | `surface.inverse-raised` | 2.38:1 | 对比不足 | 低于 3.0:1 |
| `text.tertiary` | `brand.primary` | 1.65:1 | 对比不足 | 低于 3.0:1 |
| `text.tertiary` | `brand.secondary` | 1.11:1 | 对比不足 | 低于 3.0:1 |
| `text.tertiary` | `brand.accent` | 1.16:1 | 对比不足 | 低于 3.0:1 |
| `text.disabled` | `surface.canvas` | 2.50:1 | 对比不足 | 低于 3.0:1 |
| `text.disabled` | `surface.subtle` | 2.37:1 | 对比不足 | 低于 3.0:1 |
| `text.disabled` | `surface.muted` | 2.20:1 | 对比不足 | 低于 3.0:1 |
| `text.disabled` | `surface.brand-soft` | 2.17:1 | 对比不足 | 低于 3.0:1 |
| `text.disabled` | `brand.secondary-soft` | 2.24:1 | 对比不足 | 低于 3.0:1 |
| `text.disabled` | `brand.accent-soft` | 2.13:1 | 对比不足 | 低于 3.0:1 |
| `text.disabled` | `functional.success-soft` | 2.21:1 | 对比不足 | 低于 3.0:1 |
| `text.disabled` | `functional.warning-soft` | 2.23:1 | 对比不足 | 低于 3.0:1 |
| `text.disabled` | `functional.error-soft` | 2.13:1 | 对比不足 | 低于 3.0:1 |
| `text.disabled` | `functional.info-soft` | 2.17:1 | 对比不足 | 低于 3.0:1 |
| `text.disabled` | `brand.secondary` | 2.06:1 | 对比不足 | 低于 3.0:1 |
| `text.disabled` | `brand.accent` | 2.14:1 | 对比不足 | 低于 3.0:1 |
| `text.disabled` | `surface.inverse` | 7.00:1 | 语义禁令 | 深色表面用 inverse 系列 token，不用禁用色 |
| `text.disabled` | `surface.inverse-raised` | 6.03:1 | 语义禁令 | 深色表面用 inverse 系列 token，不用禁用色 |
| `text.link` | `brand.primary` | 1.11:1 | 对比不足 | 低于 3.0:1 |
| `text.link` | `brand.secondary` | 1.64:1 | 对比不足 | 低于 3.0:1 |
| `text.link` | `brand.accent` | 1.58:1 | 对比不足 | 低于 3.0:1 |
| `text.link` | `surface.inverse` | 2.06:1 | 对比不足 | 低于 3.0:1 |
| `text.link` | `surface.inverse-raised` | 1.77:1 | 对比不足 | 低于 3.0:1 |
| `text.link-visited` | `brand.primary` | 1.12:1 | 对比不足 | 低于 3.0:1 |
| `text.link-visited` | `brand.secondary` | 1.66:1 | 对比不足 | 低于 3.0:1 |
| `text.link-visited` | `brand.accent` | 1.60:1 | 对比不足 | 低于 3.0:1 |
| `text.link-visited` | `surface.inverse` | 2.03:1 | 对比不足 | 低于 3.0:1 |
| `text.link-visited` | `surface.inverse-raised` | 1.75:1 | 对比不足 | 低于 3.0:1 |
| `functional.success` | `functional.error-soft` | 5.00:1 | 语义禁令 | 成功文案不得放在错误底色上（状态误读） |
| `functional.success` | `brand.primary` | 1.29:1 | 对比不足 | 低于 3.0:1 |
| `functional.success` | `brand.secondary` | 1.13:1 | 对比不足 | 低于 3.0:1 |
| `functional.success` | `brand.accent` | 1.09:1 | 对比不足 | 低于 3.0:1 |
| `functional.success` | `surface.inverse` | 2.98:1 | 对比不足 | 低于 3.0:1 |
| `functional.success` | `surface.inverse-raised` | 2.56:1 | 对比不足 | 低于 3.0:1 |
| `functional.warning` | `brand.primary` | 1.20:1 | 对比不足 | 低于 3.0:1 |
| `functional.warning` | `brand.secondary` | 1.22:1 | 对比不足 | 低于 3.0:1 |
| `functional.warning` | `brand.accent` | 1.17:1 | 对比不足 | 低于 3.0:1 |
| `functional.warning` | `surface.inverse` | 2.76:1 | 对比不足 | 低于 3.0:1 |
| `functional.warning` | `surface.inverse-raised` | 2.38:1 | 对比不足 | 低于 3.0:1 |
| `functional.error` | `functional.success-soft` | 5.77:1 | 语义禁令 | 错误文案不得放在成功底色上（状态误读） |
| `functional.error` | `brand.primary` | 1.16:1 | 对比不足 | 低于 3.0:1 |
| `functional.error` | `brand.secondary` | 1.26:1 | 对比不足 | 低于 3.0:1 |
| `functional.error` | `brand.accent` | 1.21:1 | 对比不足 | 低于 3.0:1 |
| `functional.error` | `surface.inverse` | 2.68:1 | 对比不足 | 低于 3.0:1 |
| `functional.error` | `surface.inverse-raised` | 2.30:1 | 对比不足 | 低于 3.0:1 |
| `functional.info` | `brand.primary` | 1.00:1 | 对比不足 | 低于 3.0:1 |
| `functional.info` | `brand.secondary` | 1.47:1 | 对比不足 | 低于 3.0:1 |
| `functional.info` | `brand.accent` | 1.41:1 | 对比不足 | 低于 3.0:1 |
| `functional.info` | `surface.inverse` | 2.30:1 | 对比不足 | 低于 3.0:1 |
| `functional.info` | `surface.inverse-raised` | 1.98:1 | 对比不足 | 低于 3.0:1 |
| `brand.secondary` | `brand.primary` | 1.47:1 | 对比不足 | 低于 3.0:1 |
| `brand.secondary` | `brand.secondary` | 1.00:1 | 对比不足 | 低于 3.0:1 |
| `brand.secondary` | `brand.accent` | 1.04:1 | 对比不足 | 低于 3.0:1 |
| `brand.secondary` | `surface.inverse-raised` | 2.92:1 | 对比不足 | 低于 3.0:1 |
| `brand.accent` | `brand.primary` | 1.41:1 | 对比不足 | 低于 3.0:1 |
| `brand.accent` | `brand.secondary` | 1.04:1 | 对比不足 | 低于 3.0:1 |
| `brand.accent` | `brand.accent` | 1.00:1 | 对比不足 | 低于 3.0:1 |
| `brand.accent` | `surface.inverse-raised` | 2.80:1 | 对比不足 | 低于 3.0:1 |
| `text.on-brand` | `surface.canvas` | 1.00:1 | 语义禁令 | 白字仅用于品牌色与深色表面 |
| `text.on-brand` | `surface.subtle` | 1.05:1 | 对比不足 | 低于 3.0:1 |
| `text.on-brand` | `surface.muted` | 1.13:1 | 对比不足 | 低于 3.0:1 |
| `text.on-brand` | `surface.brand-soft` | 1.14:1 | 语义禁令 | 白字不得用于浅底 |
| `text.on-brand` | `brand.secondary-soft` | 1.11:1 | 语义禁令 | 白字不得用于浅底 |
| `text.on-brand` | `brand.accent-soft` | 1.17:1 | 语义禁令 | 白字不得用于浅底 |
| `text.on-brand` | `functional.success-soft` | 1.13:1 | 语义禁令 | 白字不得用于浅底 |
| `text.on-brand` | `functional.warning-soft` | 1.11:1 | 语义禁令 | 白字不得用于浅底 |
| `text.on-brand` | `functional.error-soft` | 1.17:1 | 语义禁令 | 白字不得用于浅底 |
| `text.on-brand` | `functional.info-soft` | 1.14:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-primary` | `surface.canvas` | 1.05:1 | 语义禁令 | 反白文字仅用于深色表面 |
| `text.inverse-primary` | `surface.subtle` | 1.00:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-primary` | `surface.muted` | 1.07:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-primary` | `surface.brand-soft` | 1.08:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-primary` | `brand.secondary-soft` | 1.05:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-primary` | `brand.accent-soft` | 1.10:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-primary` | `functional.success-soft` | 1.07:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-primary` | `functional.warning-soft` | 1.05:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-primary` | `functional.error-soft` | 1.11:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-primary` | `functional.info-soft` | 1.08:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-secondary` | `surface.canvas` | 1.64:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-secondary` | `surface.subtle` | 1.55:1 | 语义禁令 | 反白文字仅用于深色表面 |
| `text.inverse-secondary` | `surface.muted` | 1.44:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-secondary` | `surface.brand-soft` | 1.42:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-secondary` | `brand.secondary-soft` | 1.46:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-secondary` | `brand.accent-soft` | 1.40:1 | 语义禁令 | 反白文字仅用于深色表面 |
| `text.inverse-secondary` | `functional.success-soft` | 1.44:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-secondary` | `functional.warning-soft` | 1.46:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-secondary` | `functional.error-soft` | 1.39:1 | 对比不足 | 低于 3.0:1 |
| `text.inverse-secondary` | `functional.info-soft` | 1.42:1 | 对比不足 | 低于 3.0:1 |

设计稿评审与代码评审都以此表为准：出现在禁用组合中的用法一律退回修改，不接受「看起来还行」。

## 6. 深色背景用色规则（活动海报 · 驾驶舱大屏）

深色表面不使用纯黑 `#000000`：纯黑会让细线消失，也让投影与层次无法表达。基础深色为：

| 色值 | token | 用途 |
|---|---|---|
| `#131A22` | `color.surface.inverse` | 驾驶舱页头、海报底色 |
| `#1E2732` | `color.surface.inverse-raised` | 深底上的卡片、图表容器 |
| `#2C3744` | `color.border.inverse` | 深底分隔线 |
| `#55616E` | `color.border.inverse-strong` | 深底输入边框（3:1） |

规则：

1. 深色底上的正文只用 `color.text.inverse-primary`（对比 16.60:1，在 raised 上 14.30:1）。
2. 补充说明用 `color.text.inverse-secondary`（inverse 上 10.67:1，raised 上 9.19:1），不得再往下降一档。
3. 深色底上的数据系列一律用 `color.chart.categorical-*-dark`，不得把浅色板调透明度代替。
4. 深色底上的分隔线最浅到 `border.inverse-strong`；再浅会与正文抢注意力，再深则看不见。
5. 深底不用 `color.functional.*-soft` 这类浅底 token 做卡片：浅底会打破整块的深色平衡，
   且这些浅底上的文字色是为浅底准备的，混用会同时失去对比与语义。
6. 大屏按最远观看距离放大字号：正文 ≥ 24px，图表轴标签 ≥ 18px，且只从深色板取色。

![深色表面示例](../out/fig-dark-surface.png)

## 7. 数据可视化配色

### 7.1 分类色板（12 色，按系列顺序取用）

| 系列 | 色值 | RGB | token | 红色盲模拟 | 绿色盲模拟 |
|---|---|---|---|---|---|
| 1 | `#12539E` | rgb(18, 83, 158) | `color.chart.categorical-1` | #295AA1 | #004E9D |
| 2 | `#E0A020` | rgb(224, 160, 32) | `color.chart.categorical-2` | #B8A200 | #C7B227 |
| 3 | `#0F7B6C` | rgb(15, 123, 108) | `color.chart.categorical-3` | #75736B | #68696D |
| 4 | `#56A8D6` | rgb(86, 168, 214) | `color.chart.categorical-4` | #92A7D8 | #819AD5 |
| 5 | `#7BBFA0` | rgb(123, 191, 160) | `color.chart.categorical-5` | #BDB69E | #B1AEA2 |
| 6 | `#C7561B` | rgb(199, 86, 27) | `color.chart.categorical-6` | #76680F | #928216 |
| 7 | `#4B6CC1` | rgb(75, 108, 193) | `color.chart.categorical-7` | #4575C4 | #336BBF |
| 8 | `#8A7550` | rgb(138, 117, 80) | `color.chart.categorical-8` | #7E754D | #837A51 |
| 9 | `#4E5967` | rgb(78, 89, 103) | `color.chart.categorical-9` | #545968 | #515767 |
| 10 | `#D98BC0` | rgb(217, 139, 192) | `color.chart.categorical-10` | #8E9CC2 | #A1A8BE |
| 11 | `#6E7A2E` | rgb(110, 122, 46) | `color.chart.categorical-11` | #827425 | #817433 |
| 12 | `#A93D77` | rgb(169, 61, 119) | `color.chart.categorical-12` | #4C5979 | #6A6C74 |

顺序不是装饰：它同时满足两件事——① 相邻两色在三种视角下都分得开；② 前若干系列里**任意两色**都分得开（不只相邻，张数见下表），所以在该范围内读者拿任意两个系列对比都不会看成同一色。下表是相邻对的实测色差（CIEDE2000，阈值 10；低于阈值的组合必须重新排序或更换色值）。

#### 分类色板（浅色）（相邻色差）

| 相邻对 | 正常视觉 | 红色盲 | 绿色盲 | 亮度差 | 判定 |
|---|---|---|---|---|---|
| 1-2 | 62.6 | 62.1 | 69.0 | 0.323 | 通过 |
| 2-3 | 44.6 | 29.4 | 39.0 | 0.257 | 通过 |
| 3-4 | 29.2 | 29.3 | 25.4 | 0.195 | 通过 |
| 4-5 | 28.6 | 29.7 | 27.3 | 0.092 | 通过 |
| 5-6 | 51.2 | 30.5 | 24.8 | 0.251 | 通过 |
| 6-7 | 45.8 | 51.5 | 55.4 | 0.028 | 通过 |
| 7-8 | 41.5 | 42.3 | 43.9 | 0.026 | 通过 |
| 8-9 | 26.6 | 26.9 | 28.7 | 0.090 | 通过 |
| 9-10 | 37.5 | 27.4 | 31.2 | 0.273 | 通过 |
| 10-11 | 56.3 | 42.5 | 36.9 | 0.196 | 通过 |
| 11-12 | 56.6 | 40.4 | 26.1 | 0.043 | 通过 |

该色板相邻对最小 ΔE00：**24.8**（阈值 10）。

#### 分类色板（深色）（相邻色差）

| 相邻对 | 正常视觉 | 红色盲 | 绿色盲 | 亮度差 | 判定 |
|---|---|---|---|---|---|
| 1-2 | 53.5 | 55.3 | 59.2 | 0.283 | 通过 |
| 2-3 | 38.8 | 22.1 | 29.6 | 0.197 | 通过 |
| 3-4 | 25.2 | 23.8 | 20.4 | 0.322 | 通过 |
| 4-5 | 20.5 | 21.4 | 20.4 | 0.083 | 通过 |
| 5-6 | 42.9 | 22.0 | 20.8 | 0.243 | 通过 |
| 6-7 | 42.2 | 45.9 | 49.2 | 0.001 | 通过 |
| 7-8 | 37.0 | 38.2 | 39.8 | 0.010 | 通过 |
| 8-9 | 23.2 | 23.1 | 25.0 | 0.016 | 通过 |
| 9-10 | 25.6 | 10.2 | 12.1 | 0.191 | 通过 |
| 10-11 | 52.7 | 38.2 | 31.1 | 0.111 | 通过 |
| 11-12 | 56.9 | 39.2 | 26.1 | 0.110 | 通过 |

该色板相邻对最小 ΔE00：**10.2**（阈值 10）。

#### 全对比色差（前 k 个系列中最小的一对，不只相邻）

| 系列范围 | 浅色底最小 ΔE00 | 深色底最小 ΔE00 | 结论 |
|---|---|---|---|
| 1~2 | 62.1 | 53.5 | 浅色：任意两色 / 深色：任意两色 |
| 1~3 | 23.5 | 22.1 | 浅色：任意两色 / 深色：任意两色 |
| 1~4 | 23.5 | 20.4 | 浅色：任意两色 / 深色：任意两色 |
| 1~5 | 20.6 | 10.7 | 浅色：任意两色 / 深色：任意两色 |
| 1~6 | 15.6 | 10.4 | 浅色：任意两色 / 深色：任意两色 |
| 1~7 | 10.3 | 5.7 | 浅色：任意两色 / 深色：需直接标注 |
| 1~8 | 10.3 | 5.7 | 浅色：任意两色 / 深色：需直接标注 |
| 1~9 | 9.0 | 5.7 | 浅色：需直接标注 / 深色：需直接标注 |
| 1~10 | 4.5 | 5.7 | 浅色：需直接标注 / 深色：需直接标注 |
| 1~11 | 4.5 | 2.7 | 浅色：需直接标注 / 深色：需直接标注 |
| 1~12 | 2.4 | 2.7 | 浅色：需直接标注 / 深色：需直接标注 |

结论写进规则：浅色底 1~8 个系列、深色底 1~6 个系列可以只靠颜色两两比较；再往后，非相邻组合在红/绿色盲下可能靠得很近，必须配合图线末端直接标注或不同线型。12 色全对的最小值是 2.4（浅色）/ 2.7（深色）——这个数字不改写：12 色板做不到「任意两色都远」，只能保证上面的分档规则。深色板可用档位少，是因为所有颜色都挤在深底的窄亮度带里（对 `surface.inverse` 5.0~11.8:1），扩不开是物理限制，不是没排好。

规则：

1. 系列上限 12；超过 12 个系列先归并为「其他」，不得循环复用颜色。
2. 系列必须按 1→12 顺序取用、不得跳号，否则相邻关系失效，色盲下的可分辨性不再成立。浅色底 1~8 个、深色底 1~6 个系列可只靠颜色区分；再往后必须加直接标注或线型/形状区分。
3. 折线宽度 ≥ 2px；柱状图相邻柱之间留 ≥ 2px 白缝，保证不依赖颜色也能分辨。
4. 图例与直接标注并用：单系列图不画图例，多系列图在图线末端直接标注名称。
5. 不用红/绿单独表达「好/坏」：状态改用图标 + 文案，颜色只做辅助。
6. 深色底改取 `-dark` 系列，顺序与浅色板一致。
7. 连续色阶的最浅/最深一档接近底色（深色底 1 档对 `surface.inverse` 为 1.20:1），它表示「最低强度」，可以作色块填充，但不得单独当作可辨识的图形或数据点：单独成点时加 1px 边框或改用中间档以上。


深色表面对应一套同序的 `-dark` 系列，逐色见下表：

#### 深色表面分类色板

| 色值 | RGB | token | 用途 |
|---|---|---|---|
| `#4D8BD8` | rgb(77, 139, 216) | `color.chart.categorical-1-dark` | 深色底上的系列 1 |
| `#F0B84A` | rgb(240, 184, 74) | `color.chart.categorical-2-dark` | 深色底上的系列 2 |
| `#3FAE97` | rgb(63, 174, 151) | `color.chart.categorical-3-dark` | 深色底上的系列 3 |
| `#A5DCF5` | rgb(165, 220, 245) | `color.chart.categorical-4-dark` | 深色底上的系列 4 |
| `#9FD3B9` | rgb(159, 211, 185) | `color.chart.categorical-5-dark` | 深色底上的系列 5 |
| `#E5824E` | rgb(229, 130, 78) | `color.chart.categorical-6-dark` | 深色底上的系列 6 |
| `#7E9BE0` | rgb(126, 155, 224) | `color.chart.categorical-7-dark` | 深色底上的系列 7 |
| `#B09672` | rgb(176, 150, 114) | `color.chart.categorical-8-dark` | 深色底上的系列 8 |
| `#8B98A6` | rgb(139, 152, 166) | `color.chart.categorical-9-dark` | 深色底上的系列 9（起需直接标注） |
| `#E8A8D2` | rgb(232, 168, 210) | `color.chart.categorical-10-dark` | 深色底上的系列 10 |
| `#9BB05A` | rgb(155, 176, 90) | `color.chart.categorical-11-dark` | 深色底上的系列 11 |
| `#D0719F` | rgb(208, 113, 159) | `color.chart.categorical-12-dark` | 深色底上的系列 12 |


### 7.2 连续色阶（7 档）

| 档位 | 色值 | RGB | token | 相对亮度 L |
|---|---|---|---|---|
| 1 | `#EAF1F9` | rgb(234, 241, 249) | `color.chart.sequential-1` | 0.872 |
| 2 | `#CFE0F1` | rgb(207, 224, 241) | `color.chart.sequential-2` | 0.729 |
| 3 | `#A9C7E4` | rgb(169, 199, 228) | `color.chart.sequential-3` | 0.549 |
| 4 | `#7FA8D3` | rgb(127, 168, 211) | `color.chart.sequential-4` | 0.372 |
| 5 | `#4F81BE` | rgb(79, 129, 190) | `color.chart.sequential-5` | 0.211 |
| 6 | `#2A5F9E` | rgb(42, 95, 158) | `color.chart.sequential-6` | 0.111 |
| 7 | `#103C78` | rgb(16, 60, 120) | `color.chart.sequential-7` | 0.047 |

亮度逐档递减：0.872 → 0.729 → 0.549 → 0.372 → 0.211 → 0.111 → 0.047，相邻档最小差 0.064，保证热力图相邻档能被眼睛分开。

深色底对应 `sequential-*-dark`（深→浅，#1B2A3E → #AED6EC），规则相同、方向相反：底越深、值越大越亮。

#### 深色表面连续色阶

| 色值 | RGB | token | 用途 |
|---|---|---|---|
| `#1B2A3E` | rgb(27, 42, 62) | `color.chart.sequential-1-dark` | 深色底连续色阶 1 |
| `#23405F` | rgb(35, 64, 95) | `color.chart.sequential-2-dark` | 深色底连续色阶 2 |
| `#2C5A83` | rgb(44, 90, 131) | `color.chart.sequential-3-dark` | 深色底连续色阶 3 |
| `#3A78A8` | rgb(58, 120, 168) | `color.chart.sequential-4-dark` | 深色底连续色阶 4 |
| `#529AC9` | rgb(82, 154, 201) | `color.chart.sequential-5-dark` | 深色底连续色阶 5 |
| `#7BB9DD` | rgb(123, 185, 221) | `color.chart.sequential-6-dark` | 深色底连续色阶 6 |
| `#AED6EC` | rgb(174, 214, 236) | `color.chart.sequential-7-dark` | 深色底连续色阶 7 |


### 7.3 深色底色板的校验

深色底 12 色相邻对最小 ΔE00 为 **10.2**（阈值 10），与浅色板同一判定口径。

- 连续色阶（浅色）：相邻档最小 ΔE00 5.5，最小亮度差 0.064
- 连续色阶（深色）：相邻档最小 ΔE00 7.5，最小亮度差 0.026

连续色阶的阈值低于分类色板（相邻档本就该接近），条件是**单调**且相邻档 ΔE00 ≥ 5；低于该值的相邻档合并，否则热力图上会出现「看起来一样」的两级。

## 8. 修订前后对照表

「实测」列按同一基准计算：前景色 token 对 canvas（`#FFFFFF`），底色 token 则以压在它上面的文字色为前景。

| # | 修订项 | 修订前 | 修订后 | 实测 | 偏差记录 | 受影响页面/组件 |
|---|---|---|---|---|---|---|
| 1 | 主色重定 | color.brand.primary #1F6FC4 | color.brand.primary #12539E | 5.08:1 → 7.61:1 | BRAND6-DEV-CLR-001 | 登录页 · 会员列表 · 主按钮 |
| 2 | 新增主色按下态 | 未定义 | color.brand.primary-strong #0B3B78 | 未定义 → 10.98:1 | BRAND6-DEV-CLR-001 | 全站按钮 |
| 3 | 新增主色浅底 | 未定义 | color.brand.primary-soft #E8F0FA | 未定义 → 6.62:1 | BRAND6-DEV-CLR-001 | 会员列表 · 标签页 |
| 4 | 辅助色重定 | color.brand.secondary #13A08B | color.brand.secondary #0F7B6C | 3.26:1 → 5.15:1 | BRAND6-DEV-CLR-002 | 入会申请表单 · 活动横幅 |
| 5 | 新增辅助色浅底 | 未定义 | color.brand.secondary-soft #E9F5F2 | 未定义 → 4.62:1 | BRAND6-DEV-CLR-011 | 徽标 · 摘要卡 |
| 6 | 新增强调色 | 未定义 | color.brand.accent #B34A15 | 未定义 → 5.37:1 | BRAND6-DEV-CLR-001 | 新标记 · 活动条 |
| 7 | 中性色阶 7 档 → 11 档，并新增可见边界色 | neutral 100~700（7 档，最深的边界色 #EDEFF2） | color.neutral.0~900（11 档）+ color.border.strong #74808D | 1.15:1 → 4.02:1 | BRAND6-DEV-CLR-003 | 管理控制台全站 · 表格 · 表单 |
| 8 | 二级文字重定 | color.text.secondary #7C8894 | color.text.secondary #55616E | 3.61:1 → 6.32:1 | BRAND6-DEV-CLR-004 | 会员列表 · 详情页 |
| 9 | 新增三级文字并限定范围 | 未定义（页面自选灰度） | color.text.tertiary #6B7684 | 未定义 → 4.61:1 | BRAND6-DEV-CLR-005 | 全站图注 · 时间戳 |
| 10 | 禁用文字重定并禁止正文使用 | color.text.disabled #B9C2CC | color.text.disabled #9AA5B1 | 1.80:1 → 2.50:1 | BRAND6-DEV-CLR-006 | 入会申请表单 · 设置页 |
| 11 | 功能色四色重定 | success #2E9E5B · warning #E08A00 · error #D93A32 · info 未定义 | success #157347 · warning #8A5300 · error #B3261E · info #12539E | 3.41:1 → 5.87:1 | BRAND6-DEV-CLR-007、BRAND6-DEV-CLR-008、BRAND6-DEV-CLR-009、BRAND6-DEV-CLR-010 | 入会完成 · 管理控制台通知 · 表单校验提示 |
| 12 | 新增功能色浅底 4 种 | 无底色 token | success-soft #E7F4EC · warning-soft #FDF1DC · error-soft #FBE9E7 · info-soft #E8F0FA | 未定义 → 5.18:1 | BRAND6-DEV-CLR-011 | 结算状态徽标 · 会员等级徽标 |
| 13 | 新增链接与已访问链接色 | 与正文同色 #131A22 | link #0B4C93 · link-visited #5B3A8E | 17.52:1 → 8.50:1 | BRAND6-DEV-CLR-016 | 帮助文档 · 知识库 |
| 14 | 数据可视化分类色板 6 色 → 12 色 | 6 色板（色盲下相邻 ΔE00 最小 6.8，mock 记录） | 12 色板（顺序重排：相邻与「前 8 色任意两色」均在阈值 10 以上） | 6.8（mock 偏差记录）→ 24.8（本次实测） | BRAND6-DEV-CLR-012 | 数据看板图表 · 报表 |
| 15 | 新增连续色阶 7 档 | 未定义（随意取渐变） | sequential-1 ~ sequential-7（#EAF1F9 → #103C78） | 新增（单调亮度，7 档） | BRAND6-DEV-CLR-013 | 数据看板热力图 |
| 16 | 新增深色底配色 | 复用浅色色板 | surface.inverse #131A22 + categorical-dark 12 色 + sequential-dark 7 色 | 未定义 → 16.60:1 | BRAND6-DEV-CLR-014 | 管理控制台驾驶舱 · 活动海报 |
| 17 | 新增焦点环色 | 与选中态同为主色 #1F6FC4 | color.border.focus #0F5FC0 | 5.08:1 → 6.14:1 | BRAND6-DEV-CLR-015 | 全站表单与按钮 |

每项修改的理由见 `docs/revision-diff.md`；偏差记录编号来自 S6-BRAND-001（本 PoC 中为 mock，见第 9 节）。

## 9. 依赖、假设与未决事项

- **S6-BRAND-001 偏差清单未交付**：`BRAND6-DEV-CLR-001…016` 是按偏差描述整理的 mock 记录，
  集中定义在 `brand/revisions.py`。拿到正式清单后只改这一处，第 1.1、8 节的表格重新生成，
  token JSON 与对比度矩阵不受影响。
- **Figma 规范页**：本 PoC 交付可复制的 token、图表与文字；Figma 页在正式交付时按同一 token 建样式，
  颜色值以 `tokens/color.tokens.json` 为唯一来源。
- **字体**：对比度判定不依赖字体，但「大字」阈值按 WCAG 定义（≥18.66px 粗体或 ≥24px）执行。
- **未覆盖**：品牌标志重绘、插画与摄影的色彩处理，不在本单范围。

## 10. 复现方式

```sh
python3 scripts/build_all.py      # 重新生成 token JSON、矩阵 CSV、图表与本章
sh scripts/test.sh                # ruff → mypy → pytest
```

本章的数字与 `out/contrast-matrix.csv`、`out/cvd-checks.csv` 完全同源；两者不一致即视为构建失败。

### 附：图

![对比度矩阵](../out/fig-contrast-matrix.png)

![分类色板与色盲模拟](../out/fig-categorical-cvd.png)

![连续色阶](../out/fig-sequential-ramp.png)

![状态徽标组合](../out/fig-badge-pairs.png)
