# brand-color-chapter — S6-BRAND-002 色彩章节修订与对比度矩阵（PoC）

把品牌规范「色彩」章节按 S6-BRAND-001 的偏差方向重做一遍，并把「对比度够不够」「色盲下能不能分辨」
变成可以重跑的数字，而不是一句“看起来还行”。

- `tokens/color.tokens.json` — 89 个颜色 token，DTCG 格式，Style Dictionary v4 可直接构建
- `docs/color-chapter.md` — 修订后的色彩章节（含 225 格对比度矩阵、深色底规则、12 色分类色板与连续色阶）
- `docs/revision-diff.md` — 修订前后对照表（每项对应偏差记录编号与受影响页面）
- `out/` — 对比度矩阵 CSV、色盲相邻色差 CSV、7 张 PNG、`brand-color-spec.svg`（Figma 可直接导入的规范页）

## 快速开始

```sh
python3 scripts/build_all.py      # 生成 token JSON、CSV、7 张图、章节与对照表（含 Style Dictionary 构建）
sh scripts/test.sh                # build → ruff → mypy → pytest（127 条），结果写入 docs/test-results.txt
```

依赖：Python 3.11+、Pillow、node 20+（Style Dictionary v4）与一套中文字体（Debian/Ubuntu：`fonts-noto-cjk`）。
`sh scripts/test.sh` 任一步失败都会以非 0 退出，CI 与本地用的是同一条命令。

## 交付物结构与验收对照

| 工单要求 | 位置 | 实测 |
|---|---|---|
| 每个颜色都有 HEX、RGB 与 token 名 | `tokens/color.tokens.json`（`$value` / `$extensions.brand.colour.rgb` / 路径即 token 名）、`docs/color-chapter.md` §3–4、§7 | 89 token 全部三件套；`test_tokens.py::test_rgb_extension_matches_the_hex_value` |
| token JSON 能被 Style Dictionary 正常构建 | `style-dictionary.config.json` → `build/css/colors.css` | 构建成功，`--color-*` 共 89 条（token `color.brand.primary` → `--color-brand-primary`）；`test_tokens.py::test_style_dictionary_build_output_uses_the_tokens` |
| 对比度矩阵覆盖全部文字色与背景色组合，每格有实测数值 | `out/contrast-matrix.csv`（长表）、`out/contrast-matrix-wide.csv`（宽表）、章节 §5 | 15 文字色 × 15 表面 = 225 格；正文可用 108 / 仅大字与图标 22 / 禁用 95 |
| 红绿色盲模拟截图，相邻色可区分 | `out/fig-categorical-cvd.png`、`out/cvd-checks.csv` | 12 色板相邻 ΔE00 最小 24.8（浅底）/ 10.2（深底），阈值 10；另有「前 8 / 前 6 色任意两色」保证 |
| 对照表每项修改都有偏差记录编号 | `docs/revision-diff.md`、章节 §8 | 17 项修改，覆盖 16 条偏差记录 |
| 深色背景用色规则 | 章节 §6、`out/fig-dark-surface.png` | 深底正文 16.60:1、补充文字 10.67:1 |
| Figma 规范页 | `out/brand-color-spec.svg`（每 token 一个具名图层，Figma 可直接导入） | 89 个 token 图层 + 8 组关键对比对；`.fig` 未提供（无 Figma 账号，见限制 2） |

## 判定口径（写进规范，也用测试锁住）

- 对比度：WCAG 2.1 相对亮度公式；正文 ≥ 4.5:1，大字（≥18.66px 粗体或 ≥24px）与图标 ≥ 3:1。
  文档、CSV、图里一律**向下取两位**，7.6176 显示 7.61 而不是 7.62；`test_chapter.py` 会检查这一条。
- 色差：CIEDE2000（实现在 `colorlab/deltae.py`，用 Sharma et al. 2005 的 18 组公开数据校验）。
- 色盲模拟：Machado, Oliveira & Fernandes (2009) severity-1.0 矩阵，在**线性光**空间相乘后回编码；
  同时支持 0..1 的 severity 插值，用于红色弱/绿色弱（常见程度远高于完全色盲）。
- 分类色板：相邻两色在正常视觉、红色盲、绿色盲三种视角下 ΔE00 均 ≥ 10（实际 24.8 / 10.2）；
  前 8 色（深色板前 6 色）任意两色也 ≥ 10，超出后必须直接标注，规则写进章节 §7.1。
- 连续色阶：相对亮度单调，且相邻档 ΔE00 ≥ 5；最浅/最深一档接近底色，只能作填充，不能单独当数据点。

## 目录

```
brand/system.py        颜色 token 唯一来源（改色只改这里）
brand/revisions.py     偏差记录（mock）与 17 项修订的前后值、理由、受影响页面
colorlab/wcag.py       相对亮度、对比度、等级判定、向下取两位
colorlab/deltae.py     CIELAB 与 CIEDE2000
colorlab/cvd.py        Machado 2009 色盲模拟
colorlab/tokens.py     DTCG 序列化与遍历
colorlab/matrix.py     对比度矩阵、白名单、语义禁令
colorlab/chapter.py    章节与对照表的生成器
colorlab/images.py     7 张图（Pillow 绘制，CJK 字体缺失时直接报错）
scripts/build_all.py   一键重建全部产物
scripts/test.sh        build → ruff → mypy → pytest（失败即非 0 退出）
tests/                 127 条测试
docs/reproduce.md      干净环境下的复现步骤与预期输出
```

## 已知限制（不含在 PoC 内）

1. **S6-BRAND-001 偏差清单未交付**：`BRAND6-DEV-CLR-001…016` 是按偏差描述整理的 mock 记录，
   集中在 `brand/revisions.py`；拿到正式清单后只改这一处即可让表 1.1 与表 8 重新对齐。
   对照表里 ΔE00 一行的「修订前 6.8」也来自这份 mock 记录，不是本次实测。
2. **Figma `.fig` 未提供**：`out/brand-color-spec.svg` 是可导入 Figma 的规范页源文件（每 token 一个可编辑图层），
   但本环境没有 Figma 账号，无法直接建文件并导出 `.fig`；客户导入 SVG 后按品牌库结构整理即可。
3. 章节中的图片是 Pillow 按 token 绘制的示意图（含色盲模拟截图），不是 Figma 导出图；正式交付会替换为 Figma 导出图。
4. 数据可视化只保证「相邻」与「前 8 / 前 6 色任意两色」在红绿色盲下可分辨；12 色做不到任意两色都远（实测最小 2.4），
   章节用分档规则与直接标注来处理，而不是声称已经解决。
5. 不含品牌标志重绘、插画与摄影的色彩处理。
