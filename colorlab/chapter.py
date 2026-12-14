"""Generate the client-facing colour chapter and the revision comparison table.

The chapter is generated rather than typed so that every number in it is the
number the test suite checks: change a token value and the prose, the tables,
the figures and the CI expectations move together.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from brand.revisions import CHANGES, DEVIATIONS, Change
from brand.system import (
    ALL_TOKENS,
    BACKGROUND_ROLES,
    BORDER,
    BY_NAME,
    CATEGORICAL,
    CATEGORICAL_DARK,
    FUNCTIONAL,
    NEUTRAL,
    SEQUENTIAL,
    SEQUENTIAL_DARK,
    SURFACE,
    TEXT,
    TEXT_ROLES,
    Token,
)
from colorlab.cvd import simulate_hex
from colorlab.deltae import delta_e2000_hex, luminance_difference
from colorlab.matrix import (
    BODY_OK,
    FORBIDDEN,
    LARGE_ONLY,
    Cell,
    allowed_pairs_by_surface,
    forbidden_pairs,
    summary,
)
from colorlab.wcag import contrast_ratio, format_ratio, parse_hex, relative_luminance, round_ratio

MIN_ADJACENT_DE = 10.0
MIN_SEQUENTIAL_DE = 5.0
HEX_RE = re.compile(r"#[0-9A-Fa-f]{6}")


def rgb_text(hex_value: str) -> str:
    """``rgb(r, g, b)`` string for a token value."""
    r, g, b = parse_hex(hex_value)
    return f"rgb({r}, {g}, {b})"


def first_hex(text: str) -> str | None:
    """First ``#RRGGBB`` inside a display string, or ``None``."""
    match = HEX_RE.search(text)
    return match.group(0) if match else None


def _short(name: str) -> str:
    return name.removeprefix("color.")


def _r(value: float) -> str:
    """Every ratio in the chapter goes through the same downward rounding."""
    return format_ratio(value)


def safe_prefix(colors: list[str]) -> int:
    """How many leading series clear MIN_ADJACENT_DE for *every* pair, not only neighbours."""
    size = 1
    for k in range(2, len(colors) + 1):
        if pairwise_min(colors, k) >= MIN_ADJACENT_DE:
            size = k
        else:
            break
    return size


def pairwise_min(colors: list[str], k: int | None = None) -> float:
    """Smallest CIEDE2000 (min over normal / protan / deutan) among the first k colours."""
    subset = colors if k is None else colors[:k]
    worst = float("inf")
    for i in range(len(subset)):
        for j in range(i + 1, len(subset)):
            a, b = subset[i], subset[j]
            worst = min(
                worst,
                delta_e2000_hex(a, b),
                delta_e2000_hex(simulate_hex(a, "protanopia"), simulate_hex(b, "protanopia")),
                delta_e2000_hex(simulate_hex(a, "deuteranopia"), simulate_hex(b, "deuteranopia")),
            )
    return worst


def _token_table(tokens: tuple[Token, ...], title: str) -> list[str]:
    lines = [f"#### {title}", "", "| 色值 | RGB | token | 用途 |", "|---|---|---|---|"]
    for token in tokens:
        lines.append(f"| `{token.value}` | {rgb_text(token.value)} | `{token.name}` | {token.usage} |")
    lines.append("")
    return lines


def _table_of(rows: list[list[str]], header: list[str]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    out.extend("| " + " | ".join(row) + " |" for row in rows)
    out.append("")
    return out


@dataclass(frozen=True)
class PaletteCheck:
    """Result of the colourblind-distinguishability check on one palette."""

    name: str
    pairs: tuple[tuple[int, int, float, float, float, float], ...]

    @property
    def worst(self) -> float:
        return min(min(p[2], p[3], p[4]) for p in self.pairs)

    @property
    def worst_luminance_step(self) -> float:
        return min(p[5] for p in self.pairs)


def palette_check(colors: list[str], name: str) -> PaletteCheck:
    """Adjacent-pair CIEDE2000 under normal vision, protanopia and deuteranopia."""
    pairs = []
    for i in range(len(colors) - 1):
        a, b = colors[i], colors[i + 1]
        pairs.append(
            (
                i + 1,
                i + 2,
                delta_e2000_hex(a, b),
                delta_e2000_hex(simulate_hex(a, "protanopia"), simulate_hex(b, "protanopia")),
                delta_e2000_hex(simulate_hex(a, "deuteranopia"), simulate_hex(b, "deuteranopia")),
                luminance_difference(a, b),
            )
        )
    return PaletteCheck(name=name, pairs=tuple(pairs))


def measure(change: Change, cat_worst: float | None = None) -> str:
    """The measured before → after figure for one revision row.

    Contrast figures are re-measured from the hex values in the row (same
    downward rounding as the matrix). The ΔE00 row takes its "after" value from
    the live palette check; the "before" figure comes from the mock deviation
    record and is labelled as such, because S6-BRAND-001's old palette was not
    supplied and cannot be re-measured here.
    """
    if change.metric == "delta":
        if change.n == 14:
            after_text = f"{cat_worst:.1f}" if cat_worst is not None else "见 7.1"
            return f"6.8（mock 偏差记录）→ {after_text}（本次实测）"
        if change.n == 15:
            return "新增（单调亮度，7 档）"
        return "—"
    if change.measure_bg is None:
        return "—"
    before_hex = first_hex(change.before)
    after_hex = first_hex(change.after)
    before_ratio = contrast_ratio(before_hex, change.measure_bg) if before_hex else None
    after_ratio = contrast_ratio(after_hex, change.measure_bg) if after_hex else None
    before_text = _r(before_ratio) if before_ratio else "未定义"
    after_text = _r(after_ratio) if after_ratio else "—"
    return f"{before_text} → {after_text}"


def build_chapter(
    cells: list[Cell],
    cat_checks: tuple[PaletteCheck, ...],
    seq_checks: tuple[PaletteCheck, ...],
) -> str:
    stats = summary(cells)
    allowed = allowed_pairs_by_surface(cells)
    forbidden = forbidden_pairs(cells)
    seq = [t.value for t in SEQUENTIAL]
    seq_dark = [t.value for t in SEQUENTIAL_DARK]

    lines: list[str] = []
    add = lines.append

    add("# 《会员空间平台 · 品牌规范》色彩章节（S6-BRAND-002 修订版）")
    add("")
    add("> 本文件是品牌规范「色彩」章节的修订全文，对应工单 S6-BRAND-002。")
    add("> 同目录 `tokens/color.tokens.json` 是 W3C Design Tokens 格式的机器可读版本，")
    add("> `out/contrast-matrix.csv` 是逐格实测的对比度数据，`docs/revision-diff.md` 是修订前后对照表。")
    add("> 文中所有对比值均按 WCAG 2.1 相对亮度公式实算（向下取两位小数），可用 `scripts/build_all.py` 复算。")
    add("")

    # ---------------------------------------------------------------- 1
    add("## 1. 适用范围与本次修订摘要")
    add("")
    add("适用对象：会员数据后台与 CRM、知识库与 SOP 工作台、资源对接、招商工作台、会员小程序、官网、管理控制台，")
    add("以及活动海报与驾驶舱大屏的静态物料。色彩只通过 token 引用，界面代码中不出现裸 HEX。")
    add("")
    add(
        f"本次修订共 {len(CHANGES)} 项，覆盖 S6-BRAND-001 偏差清单中的 "
        f"{len({d for c in CHANGES for d in c.deviations})} 条记录。核心结论："
    )
    add("")
    add(
        f"- 对比度矩阵共 {stats['total']} 格（{len(TEXT_ROLES)} 个文字色 × {len(BACKGROUND_ROLES)} 种表面），"
        f"其中 **{stats['body']} 格可用于正文**，{stats['large_only']} 格仅限大字与图标，{stats['forbidden']} 格禁用。"
    )
    add(
        f"- 禁用格中 {stats['forbidden_semantic']} 格属于「对比值即使达标也不允许」的语义禁令，"
        f"其余 {stats['forbidden'] - stats['forbidden_semantic']} 格为对比不足；两种原因在 5.2 节分列。"
    )
    cat_light = [t.value for t in CATEGORICAL]
    cat_dark_colours = [t.value for t in CATEGORICAL_DARK]
    add(
        f"- 数据可视化分类色板 12 色，在正常视觉、红色盲、绿色盲三种视角下相邻色最小 ΔE00 为 "
        f"**{cat_checks[0].worst:.1f}**（浅色底）/ **{cat_checks[1].worst:.1f}**（深色底），判定阈值 {MIN_ADJACENT_DE:.0f}。"
    )
    add(
        f"- 「任意两色」的更强保证按色板分别成立：浅色底前 **{safe_prefix(cat_light)}** 个系列、"
        f"深色底前 **{safe_prefix(cat_dark_colours)}** 个系列，两两 ΔE00 都不低于 {MIN_ADJACENT_DE:.0f}；"
        "超出的系列只保证相邻可分辨，必须配合直接标注（见 7.1）。"
    )
    add("- 新增深色背景专用配色与连续色阶，填补驾驶舱大屏与热力图的用色空白。")
    add("")

    add("### 1.1 修订项与偏差记录对应关系")
    add("")
    rows = []
    for change in CHANGES:
        before = first_hex(change.before) or "—"
        after = first_hex(change.after) or "—"
        rows.append([str(change.n), change.title, before, after, "、".join(change.deviations)])
    lines.extend(_table_of(rows, ["#", "修订项", "修订前主值", "修订后主值", "偏差记录编号"]))
    add("完整的前后值、理由与受影响页面见第 8 节与 `docs/revision-diff.md`。")
    add("")

    # ---------------------------------------------------------------- 2
    add("## 2. Token 体系与命名规则")
    add("")
    add("命名三段式：`color.<角色>.<名称>`，角色固定为 `brand`、`neutral`、`text`、`functional`、`surface`、`border`、`chart` 七类。")
    add("")
    add("- 数字档位（如 `color.neutral.600`）只表示层级，不表示固定色值；换色时档位不动、值动。")
    add("- 组件层只允许引用语义 token（如 `color.text.secondary`），禁止直接引用 `color.neutral.600`，")
    add("  这样整体换色时不必改组件。")
    add("- 深浅两套表面的同义 token 用 `inverse` 前缀区分（`color.text.primary` / `color.text.inverse-primary`）。")
    add("- 数据可视化 token 统一放在 `color.chart.*`，深色底用 `-dark` 后缀，禁止把浅色板直接放到深底上。")
    add("")
    add("token JSON 采用 DTCG 格式（`$type: \"color\"`、`$value: \"#RRGGBB\"`），Style Dictionary v4 可直接构建：")
    add("")
    add("```sh")
    add("npx style-dictionary build --config style-dictionary.config.json")
    add("# 产出 build/css/colors.css：--color-brand-primary: #12539e; …（token 路径 color.brand.primary 一一对应）")
    add("```")
    add("")

    # ---------------------------------------------------------------- 3
    add("## 3. 基础色")
    add("")
    add("### 3.1 主色与辅助色")
    add("")
    lines.extend(_token_table(tuple(t for t in ALL_TOKENS if t.family == "brand"), "brand"))
    add("主色 `#12539E` 同时承担「按钮底色 + 正文链接」两种角色：")
    add(
        f"白字压在主色上为 {_r(contrast_ratio('#FFFFFF', '#12539E'))}，"
        f"主色文字压在 canvas 上为 {_r(contrast_ratio('#12539E', '#FFFFFF'))}，两者都过 AA 正文。"
    )
    add(
        "辅助色 `#0F7B6C` 白字对比 "
        f"{_r(contrast_ratio('#FFFFFF', '#0F7B6C'))}，压在浅底 `secondary-soft` 上为 "
        f"{_r(contrast_ratio('#0F7B6C', BY_NAME['color.brand.secondary-soft'].value))}，两处都过 AA 正文。"
    )
    add(
        f"强调色 `{BY_NAME['color.brand.accent'].value}` 白字对比 {_r(contrast_ratio('#FFFFFF', BY_NAME['color.brand.accent'].value))}，"
        f"压在 `accent-soft` 上为 {_r(contrast_ratio(BY_NAME['color.brand.accent'].value, BY_NAME['color.brand.accent-soft'].value))}，"
        "也都过 AA；但强调色仍只做线条、图标与「新」标记，不做大面积实心底——这是视觉重量规则，不是对比度妥协。"
    )
    add("「新」标记的实心底版本用 `accent-soft` 底 + 强调色文字，不用强调色实心底压白字。")
    add("")
    add("### 3.2 中性色阶")
    add("")
    lines.extend(_token_table(NEUTRAL, "neutral（11 档）"))
    steps = [
        abs(relative_luminance(parse_hex(NEUTRAL[i].value)) - relative_luminance(parse_hex(NEUTRAL[i + 1].value)))
        for i in range(len(NEUTRAL) - 1)
    ]
    add(
        f"相邻档亮度差 ΔL 最小 {min(steps):.3f}、最大 {max(steps):.3f}；"
        "分隔线 200 只作装饰（1.30:1），输入框边框 300 需配文字标签；"
        "必须独立可见的边界（状态、选中、图形轮廓）用 `border.strong`（4.02:1）。"
    )
    add("")
    add("### 3.3 表面与边框")
    add("")
    lines.extend(_token_table(SURFACE, "surface"))
    lines.extend(_token_table(BORDER, "border"))
    add(
        "非文字元素（图标、输入边框、图表坐标轴）按 WCAG 2.1 1.4.11 判 3:1："
        f"`color.border.strong` 在 canvas 上 {_r(contrast_ratio(BY_NAME['color.border.strong'].value, '#FFFFFF'))}，"
        f"`color.border.default` 为 {_r(contrast_ratio(BY_NAME['color.border.default'].value, '#FFFFFF'))}（未达 3:1，"
        "只能做“有额外文字或图标说明”的分组框，不能单独承担状态表达）。"
    )
    add("")

    # ---------------------------------------------------------------- 4
    add("## 4. 文字色与功能色")
    add("")
    lines.extend(_token_table(TEXT, "text"))
    lines.extend(_token_table(FUNCTIONAL, "functional"))
    add("状态文字与它的浅底必须成对使用，实测如下（正文 4.5:1、大字与图标 3:1）：")
    add("")
    pairs = [
        ("成功", "color.functional.success", "color.functional.success-soft"),
        ("警告", "color.functional.warning", "color.functional.warning-soft"),
        ("错误", "color.functional.error", "color.functional.error-soft"),
        ("信息", "color.functional.info", "color.functional.info-soft"),
    ]
    lines.extend(
        _table_of(
            [
                [
                    label,
                    f"`{_short(fg)}`",
                    f"`{_short(bg)}`",
                    _r(contrast_ratio(BY_NAME[fg].value, BY_NAME[bg].value)),
                    "正文可用" if contrast_ratio(BY_NAME[fg].value, BY_NAME[bg].value) >= 4.5 else "仅大字",
                ]
                for label, fg, bg in pairs
            ],
            ["状态", "文字 token", "底色 token", "对比值", "结论"],
        )
    )
    add(
        "图标与边框（非文字）同样按 3:1 判定；`color.border.strong` 在 canvas 上为 "
        f"{_r(contrast_ratio(BY_NAME['color.border.strong'].value, '#FFFFFF'))}，可用于必须有可见边界的图形。"
    )
    add("")

    # ---------------------------------------------------------------- 5
    add("## 5. 对比度矩阵")
    add("")
    add(
        "下表覆盖全部文字色 × 全部实际使用表面的组合，每格为实测对比值（向下取两位）。"
        "表面列里既有页面底色，也有徽标浅底（`success-soft` 等）与品牌区块底色；"
        "弹窗遮罩 `surface.overlay` 只是半透明遮罩，其上不放文字，故不列为表面。"
    )
    add("")
    add("| 文字 \\ 表面 | " + " | ".join(f"`{_short(s)}`" for s in BACKGROUND_ROLES) + " |")
    add("|---|" + "|".join(["---:"] * len(BACKGROUND_ROLES)) + "|")
    index = {(c.text, c.surface): c for c in cells}
    for text in TEXT_ROLES:
        row = [f"`{_short(text)}` {BY_NAME[text].value}"]
        for surface in BACKGROUND_ROLES:
            cell = index[(text, surface)]
            mark = {BODY_OK: "✓", LARGE_ONLY: "△", FORBIDDEN: "✕"}[cell.verdict]
            row.append(f"{mark} {round_ratio(cell.ratio):.2f}")
        add("| " + " | ".join(row) + " |")
    add("")
    add("图例：✓ 正文可用（≥4.5:1）· △ 仅限大字（≥18.66px 粗体或 ≥24px）与图标（≥3:1）· ✕ 禁用。")
    add("")

    add("### 5.1 每种表面的正文用色白名单")
    add("")
    for surface in BACKGROUND_ROLES:
        names = allowed[surface]
        if names:
            add(f"- `{_short(surface)}`: " + "、".join(f"`{_short(n)}`" for n in names))
        else:
            add(f"- `{_short(surface)}`: **无**——不放正文，只放图形或大字号数字")
    add("")

    add("### 5.2 明确禁止的组合")
    add("")
    rows = [
        [
            f"`{_short(c.text)}`",
            f"`{_short(c.surface)}`",
            _r(c.ratio),
            "语义禁令" if c.semantic else "对比不足",
            c.reason,
        ]
        for c in forbidden
    ]
    lines.extend(_table_of(rows, ["文字 token", "表面 token", "实测值", "类别", "禁止理由"]))
    add("设计稿评审与代码评审都以此表为准：出现在禁用组合中的用法一律退回修改，不接受「看起来还行」。")
    add("")

    # ---------------------------------------------------------------- 6
    add("## 6. 深色背景用色规则（活动海报 · 驾驶舱大屏）")
    add("")
    add("深色表面不使用纯黑 `#000000`：纯黑会让细线消失，也让投影与层次无法表达。基础深色为：")
    add("")
    lines.extend(
        _table_of(
            [
                [f"`{BY_NAME['color.surface.inverse'].value}`", "`color.surface.inverse`", "驾驶舱页头、海报底色"],
                [f"`{BY_NAME['color.surface.inverse-raised'].value}`", "`color.surface.inverse-raised`", "深底上的卡片、图表容器"],
                [f"`{BY_NAME['color.border.inverse'].value}`", "`color.border.inverse`", "深底分隔线"],
                [f"`{BY_NAME['color.border.inverse-strong'].value}`", "`color.border.inverse-strong`", "深底输入边框（3:1）"],
            ],
            ["色值", "token", "用途"],
        )
    )
    add("规则：")
    add("")
    add(
        "1. 深色底上的正文只用 `color.text.inverse-primary`（对比 "
        f"{_r(contrast_ratio(BY_NAME['color.text.inverse-primary'].value, BY_NAME['color.surface.inverse'].value))}，"
        f"在 raised 上 {_r(contrast_ratio(BY_NAME['color.text.inverse-primary'].value, BY_NAME['color.surface.inverse-raised'].value))}）。"
    )
    add(
        "2. 补充说明用 `color.text.inverse-secondary`（inverse 上 "
        f"{_r(contrast_ratio(BY_NAME['color.text.inverse-secondary'].value, BY_NAME['color.surface.inverse'].value))}，"
        f"raised 上 {_r(contrast_ratio(BY_NAME['color.text.inverse-secondary'].value, BY_NAME['color.surface.inverse-raised'].value))}），不得再往下降一档。"
    )
    add("3. 深色底上的数据系列一律用 `color.chart.categorical-*-dark`，不得把浅色板调透明度代替。")
    add("4. 深色底上的分隔线最浅到 `border.inverse-strong`；再浅会与正文抢注意力，再深则看不见。")
    add("5. 深底不用 `color.functional.*-soft` 这类浅底 token 做卡片：浅底会打破整块的深色平衡，")
    add("   且这些浅底上的文字色是为浅底准备的，混用会同时失去对比与语义。")
    add("6. 大屏按最远观看距离放大字号：正文 ≥ 24px，图表轴标签 ≥ 18px，且只从深色板取色。")
    add("")
    add("![深色表面示例](../out/fig-dark-surface.png)")
    add("")

    # ---------------------------------------------------------------- 7
    add("## 7. 数据可视化配色")
    add("")
    add("### 7.1 分类色板（12 色，按系列顺序取用）")
    add("")
    rows = []
    for i, token in enumerate(CATEGORICAL, 1):
        rows.append(
            [
                str(i),
                f"`{token.value}`",
                rgb_text(token.value),
                f"`{token.name}`",
                simulate_hex(token.value, "protanopia"),
                simulate_hex(token.value, "deuteranopia"),
            ]
        )
    lines.extend(_table_of(rows, ["系列", "色值", "RGB", "token", "红色盲模拟", "绿色盲模拟"]))
    add(
        "顺序不是装饰：它同时满足两件事——① 相邻两色在三种视角下都分得开；"
        f"② 前若干系列里**任意两色**都分得开（不只相邻，张数见下表），"
        "所以在该范围内读者拿任意两个系列对比都不会看成同一色。下表是相邻对的实测色差"
        f"（CIEDE2000，阈值 {MIN_ADJACENT_DE:.0f}；低于阈值的组合必须重新排序或更换色值）。"
    )
    add("")
    for check in cat_checks:
        rows = [
            [
                f"{a}-{b}",
                f"{norm:.1f}",
                f"{prot:.1f}",
                f"{deut:.1f}",
                f"{lum:.3f}",
                "通过" if min(norm, prot, deut) >= MIN_ADJACENT_DE else "**不通过**",
            ]
            for a, b, norm, prot, deut, lum in check.pairs
        ]
        add(f"#### {check.name}（相邻色差）")
        add("")
        lines.extend(_table_of(rows, ["相邻对", "正常视觉", "红色盲", "绿色盲", "亮度差", "判定"]))
        add(f"该色板相邻对最小 ΔE00：**{check.worst:.1f}**（阈值 {MIN_ADJACENT_DE:.0f}）。")
        add("")
    light_colours = [t.value for t in CATEGORICAL]
    dark_colours = [t.value for t in CATEGORICAL_DARK]
    light_safe, dark_safe = safe_prefix(light_colours), safe_prefix(dark_colours)
    rows = []
    for k in range(2, len(light_colours) + 1):
        rows.append(
            [
                f"1~{k}",
                f"{pairwise_min(light_colours, k):.1f}",
                f"{pairwise_min(dark_colours, k):.1f}",
                ("浅色：任意两色" if k <= light_safe else "浅色：需直接标注")
                + " / "
                + ("深色：任意两色" if k <= dark_safe else "深色：需直接标注"),
            ]
        )
    add("#### 全对比色差（前 k 个系列中最小的一对，不只相邻）")
    add("")
    lines.extend(_table_of(rows, ["系列范围", "浅色底最小 ΔE00", "深色底最小 ΔE00", "结论"]))
    add(
        f"结论写进规则：浅色底 1~{light_safe} 个系列、深色底 1~{dark_safe} 个系列可以只靠颜色两两比较；"
        "再往后，非相邻组合在红/绿色盲下可能靠得很近，必须配合图线末端直接标注或不同线型。"
        "12 色全对的最小值是 "
        f"{pairwise_min(light_colours):.1f}（浅色）/ {pairwise_min(dark_colours):.1f}（深色）——"
        "这个数字不改写：12 色板做不到「任意两色都远」，只能保证上面的分档规则。"
        "深色板可用档位少，是因为所有颜色都挤在深底的窄亮度带里（对 `surface.inverse` 5.0~11.8:1），"
        "扩不开是物理限制，不是没排好。"
    )
    add("")
    add("规则：")
    add("")
    add("1. 系列上限 12；超过 12 个系列先归并为「其他」，不得循环复用颜色。")
    add(
        "2. 系列必须按 1→12 顺序取用、不得跳号，否则相邻关系失效，色盲下的可分辨性不再成立。"
        f"浅色底 1~{safe_prefix([t.value for t in CATEGORICAL])} 个、深色底 1~{safe_prefix([t.value for t in CATEGORICAL_DARK])} 个系列"
        "可只靠颜色区分；再往后必须加直接标注或线型/形状区分。"
    )
    add("3. 折线宽度 ≥ 2px；柱状图相邻柱之间留 ≥ 2px 白缝，保证不依赖颜色也能分辨。")
    add("4. 图例与直接标注并用：单系列图不画图例，多系列图在图线末端直接标注名称。")
    add("5. 不用红/绿单独表达「好/坏」：状态改用图标 + 文案，颜色只做辅助。")
    add("6. 深色底改取 `-dark` 系列，顺序与浅色板一致。")
    add(
        "7. 连续色阶的最浅/最深一档接近底色（深色底 1 档对 `surface.inverse` 为 "
        f"{_r(contrast_ratio(seq_dark[0], BY_NAME['color.surface.inverse'].value))}），"
        "它表示「最低强度」，可以作色块填充，但不得单独当作可辨识的图形或数据点："
        "单独成点时加 1px 边框或改用中间档以上。"
    )
    add("")
    add("")
    add("深色表面对应一套同序的 `-dark` 系列，逐色见下表：")
    add("")
    lines.extend(_token_table(CATEGORICAL_DARK, "深色表面分类色板"))
    add("")
    add("### 7.2 连续色阶（7 档）")
    add("")
    rows = []
    for i, token in enumerate(SEQUENTIAL, 1):
        rows.append(
            [
                str(i),
                f"`{token.value}`",
                rgb_text(token.value),
                f"`{token.name}`",
                f"{relative_luminance(parse_hex(token.value)):.3f}",
            ]
        )
    lines.extend(_table_of(rows, ["档位", "色值", "RGB", "token", "相对亮度 L"]))
    lum = [relative_luminance(parse_hex(v)) for v in seq]
    add(
        f"亮度逐档递减：{' → '.join(f'{x:.3f}' for x in lum)}，相邻档最小差 {min(lum[i] - lum[i + 1] for i in range(len(lum) - 1)):.3f}，"
        "保证热力图相邻档能被眼睛分开。"
    )
    add("")
    add(
        f"深色底对应 `sequential-*-dark`（深→浅，{seq_dark[0]} → {seq_dark[-1]}），规则相同、方向相反：底越深、值越大越亮。"
    )
    add("")
    lines.extend(_token_table(SEQUENTIAL_DARK, "深色表面连续色阶"))
    add("")
    add("### 7.3 深色底色板的校验")
    add("")
    dark_check = next(c for c in cat_checks if "深色" in c.name)
    add(
        f"深色底 12 色相邻对最小 ΔE00 为 **{dark_check.worst:.1f}**（阈值 {MIN_ADJACENT_DE:.0f}），"
        "与浅色板同一判定口径。"
    )
    add("")
    for check in seq_checks:
        add(f"- {check.name}：相邻档最小 ΔE00 {check.worst:.1f}，最小亮度差 {check.worst_luminance_step:.3f}")
    add("")
    add(
        f"连续色阶的阈值低于分类色板（相邻档本就该接近），条件是**单调**且相邻档 ΔE00 ≥ {MIN_SEQUENTIAL_DE:.0f}；"
        "低于该值的相邻档合并，否则热力图上会出现「看起来一样」的两级。"
    )
    add("")

    # ---------------------------------------------------------------- 8
    add("## 8. 修订前后对照表")
    add("")
    add("「实测」列按同一基准计算：前景色 token 对 canvas（`#FFFFFF`），底色 token 则以压在它上面的文字色为前景。")
    add("")
    rows = []
    for change in CHANGES:
        rows.append(
            [
                str(change.n),
                change.title,
                change.before,
                change.after,
                measure(change, cat_checks[0].worst),
                "、".join(change.deviations),
                change.pages,
            ]
        )
    lines.extend(_table_of(rows, ["#", "修订项", "修订前", "修订后", "实测", "偏差记录", "受影响页面/组件"]))
    add("每项修改的理由见 `docs/revision-diff.md`；偏差记录编号来自 S6-BRAND-001（本 PoC 中为 mock，见第 9 节）。")
    add("")

    # ---------------------------------------------------------------- 9
    add("## 9. 依赖、假设与未决事项")
    add("")
    add("- **S6-BRAND-001 偏差清单未交付**：`BRAND6-DEV-CLR-001…016` 是按偏差描述整理的 mock 记录，")
    add("  集中定义在 `brand/revisions.py`。拿到正式清单后只改这一处，第 1.1、8 节的表格重新生成，")
    add("  token JSON 与对比度矩阵不受影响。")
    add("- **Figma 规范页**：本 PoC 交付可复制的 token、图表与文字；Figma 页在正式交付时按同一 token 建样式，")
    add("  颜色值以 `tokens/color.tokens.json` 为唯一来源。")
    add("- **字体**：对比度判定不依赖字体，但「大字」阈值按 WCAG 定义（≥18.66px 粗体或 ≥24px）执行。")
    add("- **未覆盖**：品牌标志重绘、插画与摄影的色彩处理，不在本单范围。")
    add("")

    # ---------------------------------------------------------------- 10
    add("## 10. 复现方式")
    add("")
    add("```sh")
    add("python3 scripts/build_all.py      # 重新生成 token JSON、矩阵 CSV、图表与本章")
    add("sh scripts/test.sh                # ruff → mypy → pytest")
    add("```")
    add("")
    add("本章的数字与 `out/contrast-matrix.csv`、`out/cvd-checks.csv` 完全同源；两者不一致即视为构建失败。")
    add("")
    add("### 附：图")
    add("")
    add("![对比度矩阵](../out/fig-contrast-matrix.png)")
    add("")
    add("![分类色板与色盲模拟](../out/fig-categorical-cvd.png)")
    add("")
    add("![连续色阶](../out/fig-sequential-ramp.png)")
    add("")
    add("![状态徽标组合](../out/fig-badge-pairs.png)")
    add("")
    return "\n".join(lines)


def build_revision_diff(cat_worst: float | None = None) -> str:
    """The before/after table as a standalone document."""
    lines = ["# 修订前后对照表（S6-BRAND-002）", ""]
    lines.append(
        "每行对应 S6-BRAND-001 偏差清单中的至少一条记录；对比度一列由本文件中的色值实算（向下取两位），"
        "ΔE00 一列的前值来自 mock 偏差记录、后值由本次色板实测。"
    )
    lines.append("")
    for change in CHANGES:
        lines.append(f"## {change.n}. {change.title}")
        lines.append("")
        lines.append(f"- 修订前：{change.before}")
        lines.append(f"- 修订后：{change.after}")
        lines.append(f"- 实测：{measure(change, cat_worst)}")
        lines.append(f"- 理由：{change.reason}")
        lines.append(f"- 偏差记录：{'、'.join(change.deviations)}")
        lines.append(f"- 受影响页面/组件：{change.pages}")
        lines.append("")
    lines.append("## 偏差记录（mock 清单）")
    lines.append("")
    lines.append("| 编号 | 问题 | 实测 | 严重度 | 受影响页面 |")
    lines.append("|---|---|---|---|---|")
    for deviation in DEVIATIONS:
        lines.append(
            f"| {deviation.id} | {deviation.title} | {deviation.measured} | {deviation.severity} | {deviation.affected} |"
        )
    lines.append("")
    return "\n".join(lines)
