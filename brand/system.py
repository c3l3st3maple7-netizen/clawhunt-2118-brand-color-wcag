"""Single source of truth for the revised brand colour system.

Every number in the generated chapter, token JSON, comparison table and
images is derived from this module, so the documents cannot drift from the
values a reviewer will measure.

Token naming follows ``color.<role>.<name>``; the token JSON in
``tokens/color.tokens.json`` is the DTCG (W3C Design Tokens Community Group)
serialisation of what is declared here. Descriptions are written in Chinese
because they are copied verbatim into the client-facing chapter.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Token:
    """One colour token.

    ``name`` is the dotted token name (``color.brand.primary``); ``value`` is
    an upper-case ``#RRGGBB`` string; ``usage`` is the sentence that goes into
    the chapter's usage column.
    """

    name: str
    value: str
    usage: str
    family: str
    note: str = ""

    @property
    def short(self) -> str:
        return self.name.removeprefix("color.")


def _t(family: str, name: str, value: str, usage: str, note: str = "") -> Token:
    return Token(name=f"color.{family}.{name}", value=value, usage=usage, family=family, note=note)


# --------------------------------------------------------------------------
# 1. Core palette
# --------------------------------------------------------------------------

BRAND: tuple[Token, ...] = (
    _t("brand", "primary", "#12539E", "主色。标志、主按钮、选中态、正文链接下划线"),
    _t("brand", "primary-strong", "#0B3B78", "主色按下/悬停态，深色强调"),
    _t("brand", "primary-soft", "#E8F0FA", "选中行与标签的浅底、信息徽标背景"),
    _t("brand", "secondary", "#0F7B6C", "辅助色。次级按钮、完成指标、次要用色"),
    _t("brand", "secondary-soft", "#E9F5F2", "辅助色的浅底（徽标底色，上面放辅助色文字仍达 AA 正文）"),
    _t("brand", "accent", "#B34A15", "强调色。仅用于「新」标记与活动，不做大色块底"),
    _t("brand", "accent-soft", "#FBEADF", "强调色的浅底（「新」标记底色）"),
)

NEUTRAL: tuple[Token, ...] = (
    _t("neutral", "0", "#FFFFFF", "最高层表面（卡片、弹窗正文）"),
    _t("neutral", "50", "#F7F9FB", "页面底色、区块浅底"),
    _t("neutral", "100", "#EEF1F5", "表头、分隔区块底色"),
    _t("neutral", "200", "#DCE2E9", "分隔线、表格边线"),
    _t("neutral", "300", "#C2CBD5", "输入框默认边框"),
    _t("neutral", "400", "#9AA5B1", "禁用态图标与文字"),
    _t("neutral", "500", "#74808D", "三级文字、图注"),
    _t("neutral", "600", "#55616E", "二级文字"),
    _t("neutral", "700", "#3C4753", "深色底上的次级区块与描边（不作正文色，正文用 text.inverse-*）"),
    _t("neutral", "800", "#262F3A", "深色表面（侧边栏）"),
    _t("neutral", "900", "#131A22", "一级文字、深色画布"),
)

TEXT: tuple[Token, ...] = (
    _t("text", "primary", "#131A22", "正文与标题默认色，仅用于浅色表面"),
    _t("text", "secondary", "#55616E", "补充说明、表格次要信息"),
    _t("text", "tertiary", "#6B7684", "图注与时间戳，仅在 canvas 上使用（浅底上降为仅大字）"),
    _t("text", "disabled", "#9AA5B1", "禁用文字，禁止用作正文"),
    _t("text", "inverse-primary", "#F7F9FB", "深色表面上的正文"),
    _t("text", "inverse-secondary", "#C2CBD5", "深色表面上的补充说明"),
    _t("text", "link", "#0B4C93", "正文内链接"),
    _t("text", "link-visited", "#5B3A8E", "已访问链接"),
    _t("text", "on-brand", "#FFFFFF", "brand.primary 底上的文字"),
)

FUNCTIONAL: tuple[Token, ...] = (
    _t("functional", "success", "#157347", "成功状态文字与图标"),
    _t("functional", "success-soft", "#E7F4EC", "成功徽标与提示条背景"),
    _t("functional", "warning", "#8A5300", "警告状态文字与图标"),
    _t("functional", "warning-soft", "#FDF1DC", "警告徽标与提示条背景"),
    _t("functional", "error", "#B3261E", "错误状态文字、图标与边框"),
    _t("functional", "error-soft", "#FBE9E7", "错误徽标与提示条背景"),
    _t("functional", "info", "#12539E", "信息状态文字与图标（与主色同值）"),
    _t("functional", "info-soft", "#E8F0FA", "信息徽标与提示条背景"),
)

SURFACE: tuple[Token, ...] = (
    _t("surface", "canvas", "#FFFFFF", "页面默认底色"),
    _t("surface", "subtle", "#F7F9FB", "区块底色、卡片内分区"),
    _t("surface", "muted", "#EEF1F5", "表头、禁用区域"),
    _t("surface", "brand", "#12539E", "品牌区块底色（CTA 横幅、登录页右栏）"),
    _t("surface", "brand-soft", "#E8F0FA", "品牌区块浅底"),
    _t("surface", "inverse", "#131A22", "深色底（侧边栏、驾驶舱页头）"),
    _t("surface", "inverse-raised", "#1E2732", "深色底上的卡片"),
    _t("surface", "overlay", "#131A22", "弹窗后的遮罩层（60% 不透明）"),
)

BORDER: tuple[Token, ...] = (
    _t("border", "subtle", "#DCE2E9", "表格与卡片内部分隔线"),
    _t("border", "default", "#C2CBD5", "输入框默认边框"),
    _t("border", "strong", "#74808D", "强调边框、图形边界（满足 3:1）"),
    _t("border", "brand", "#12539E", "输入框选中边框"),
    _t("border", "error", "#B3261E", "错误输入框边框"),
    _t("border", "focus", "#0F5FC0", "键盘焦点环（2px 外描边）"),
    _t("border", "inverse", "#2C3744", "深色表面上的分隔线"),
    _t("border", "inverse-strong", "#55616E", "深色表面上的输入边框（满足 3:1）"),
)

# --------------------------------------------------------------------------
# 2. Data-visualisation palettes
# --------------------------------------------------------------------------

# Series order is chosen so that (a) every *adjacent* pair clears CIEDE2000 >= 10
# under normal vision, protanopia and deuteranopia, and (b) the first EIGHT series
# clear >= 10 for *every* pair, not only neighbours, so an 8-series chart is safe
# whichever series a reader compares. Series 9-12 keep the neighbour guarantee
# only and therefore require direct labels (chapter section 7, tests).
CATEGORICAL: tuple[Token, ...] = (
    _t("chart", "categorical-1", "#12539E", "系列 1（默认系列）"),
    _t("chart", "categorical-2", "#E0A020", "系列 2"),
    _t("chart", "categorical-3", "#0F7B6C", "系列 3"),
    _t("chart", "categorical-4", "#56A8D6", "系列 4"),
    _t("chart", "categorical-5", "#7BBFA0", "系列 5"),
    _t("chart", "categorical-6", "#C7561B", "系列 6"),
    _t("chart", "categorical-7", "#4B6CC1", "系列 7"),
    _t("chart", "categorical-8", "#8A7550", "系列 8"),
    _t("chart", "categorical-9", "#4E5967", "系列 9（起需直接标注）"),
    _t("chart", "categorical-10", "#D98BC0", "系列 10"),
    _t("chart", "categorical-11", "#6E7A2E", "系列 11"),
    _t("chart", "categorical-12", "#A93D77", "系列 12"),
)

CATEGORICAL_DARK: tuple[Token, ...] = (
    _t("chart", "categorical-1-dark", "#4D8BD8", "深色底上的系列 1"),
    _t("chart", "categorical-2-dark", "#F0B84A", "深色底上的系列 2"),
    _t("chart", "categorical-3-dark", "#3FAE97", "深色底上的系列 3"),
    _t("chart", "categorical-4-dark", "#A5DCF5", "深色底上的系列 4"),
    _t("chart", "categorical-5-dark", "#9FD3B9", "深色底上的系列 5"),
    _t("chart", "categorical-6-dark", "#E5824E", "深色底上的系列 6"),
    _t("chart", "categorical-7-dark", "#7E9BE0", "深色底上的系列 7"),
    _t("chart", "categorical-8-dark", "#B09672", "深色底上的系列 8"),
    _t("chart", "categorical-9-dark", "#8B98A6", "深色底上的系列 9（起需直接标注）"),
    _t("chart", "categorical-10-dark", "#E8A8D2", "深色底上的系列 10"),
    _t("chart", "categorical-11-dark", "#9BB05A", "深色底上的系列 11"),
    _t("chart", "categorical-12-dark", "#D0719F", "深色底上的系列 12"),
)

SEQUENTIAL: tuple[Token, ...] = (
    _t("chart", "sequential-1", "#EAF1F9", "连续色阶 1（最浅）"),
    _t("chart", "sequential-2", "#CFE0F1", "连续色阶 2"),
    _t("chart", "sequential-3", "#A9C7E4", "连续色阶 3"),
    _t("chart", "sequential-4", "#7FA8D3", "连续色阶 4"),
    _t("chart", "sequential-5", "#4F81BE", "连续色阶 5"),
    _t("chart", "sequential-6", "#2A5F9E", "连续色阶 6"),
    _t("chart", "sequential-7", "#103C78", "连续色阶 7（最深）"),
)

SEQUENTIAL_DARK: tuple[Token, ...] = (
    _t("chart", "sequential-1-dark", "#1B2A3E", "深色底连续色阶 1"),
    _t("chart", "sequential-2-dark", "#23405F", "深色底连续色阶 2"),
    _t("chart", "sequential-3-dark", "#2C5A83", "深色底连续色阶 3"),
    _t("chart", "sequential-4-dark", "#3A78A8", "深色底连续色阶 4"),
    _t("chart", "sequential-5-dark", "#529AC9", "深色底连续色阶 5"),
    _t("chart", "sequential-6-dark", "#7BB9DD", "深色底连续色阶 6"),
    _t("chart", "sequential-7-dark", "#AED6EC", "深色底连续色阶 7"),
)

ALL_TOKENS: tuple[Token, ...] = (
    BRAND
    + NEUTRAL
    + TEXT
    + FUNCTIONAL
    + SURFACE
    + BORDER
    + CATEGORICAL
    + CATEGORICAL_DARK
    + SEQUENTIAL
    + SEQUENTIAL_DARK
)

BY_NAME: dict[str, Token] = {t.name: t for t in ALL_TOKENS}

# --------------------------------------------------------------------------
# 3. Named groups used by the contrast matrix
# --------------------------------------------------------------------------

# Text colours that appear on type in the product: the matrix rows.
TEXT_ROLES: tuple[str, ...] = (
    "color.text.primary",
    "color.text.secondary",
    "color.text.tertiary",
    "color.text.disabled",
    "color.text.link",
    "color.text.link-visited",
    "color.functional.success",
    "color.functional.warning",
    "color.functional.error",
    "color.functional.info",
    "color.brand.secondary",
    "color.brand.accent",
    "color.text.on-brand",
    "color.text.inverse-primary",
    "color.text.inverse-secondary",
)

# Surfaces the product actually puts text on: the matrix columns.
BACKGROUND_ROLES: tuple[str, ...] = (
    "color.surface.canvas",
    "color.surface.subtle",
    "color.surface.muted",
    "color.surface.brand-soft",
    "color.brand.secondary-soft",
    "color.brand.accent-soft",
    "color.functional.success-soft",
    "color.functional.warning-soft",
    "color.functional.error-soft",
    "color.functional.info-soft",
    "color.brand.primary",
    "color.brand.secondary",
    "color.brand.accent",
    "color.surface.inverse",
    "color.surface.inverse-raised",
)

# Combinations the chapter forbids even when the ratio passes: the reason is
# meaning, not readability (white on white-soft reads as a rendering bug).
FORBIDDEN_BY_SEMANTICS: tuple[tuple[str, str, str], ...] = (
    ("color.functional.error", "color.functional.success-soft", "错误文案不得放在成功底色上（状态误读）"),
    ("color.functional.success", "color.functional.error-soft", "成功文案不得放在错误底色上（状态误读）"),
    ("color.text.on-brand", "color.surface.canvas", "白字仅用于品牌色与深色表面"),
    ("color.text.inverse-primary", "color.surface.canvas", "反白文字仅用于深色表面"),
    ("color.text.inverse-secondary", "color.surface.subtle", "反白文字仅用于深色表面"),
    ("color.text.on-brand", "color.surface.brand-soft", "白字不得用于浅底"),
    ("color.text.on-brand", "color.functional.success-soft", "白字不得用于浅底"),
    ("color.text.on-brand", "color.functional.warning-soft", "白字不得用于浅底"),
    ("color.text.on-brand", "color.functional.error-soft", "白字不得用于浅底"),
    ("color.text.on-brand", "color.brand.secondary-soft", "白字不得用于浅底"),
    ("color.text.on-brand", "color.brand.accent-soft", "白字不得用于浅底"),
    ("color.text.inverse-secondary", "color.brand.accent-soft", "反白文字仅用于深色表面"),
    ("color.text.disabled", "color.surface.inverse", "深色表面用 inverse 系列 token，不用禁用色"),
    ("color.text.disabled", "color.surface.inverse-raised", "深色表面用 inverse 系列 token，不用禁用色"),
)


def hex_of(token: str) -> str:
    """Return the ``#RRGGBB`` value of a token name."""
    return BY_NAME[token].value


def categorical() -> list[str]:
    """Categorical series colours in series order."""
    return [t.value for t in CATEGORICAL]


def categorical_dark() -> list[str]:
    """Categorical series colours for dark surfaces, in series order."""
    return [t.value for t in CATEGORICAL_DARK]


def sequential() -> list[str]:
    """Sequential ramp, light to dark."""
    return [t.value for t in SEQUENTIAL]


def sequential_dark() -> list[str]:
    """Sequential ramp for dark surfaces, dark to light."""
    return [t.value for t in SEQUENTIAL_DARK]
