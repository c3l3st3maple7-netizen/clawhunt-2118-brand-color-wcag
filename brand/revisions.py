"""Revision register: deviation records and the before/after change table.

The deviation list of S6-BRAND-001 is a prerequisite unit that has not been
handed to this PoC, so the identifiers below are *mock* records kept in one
place. The unit allows a mock for its prerequisite ("可先用接口桩或 mock"), and
the change table is keyed by these identifiers, so replacing them with the
client's real list is a one-file edit that re-generates every table.

``measure_bg`` is the surface a row's contrast is measured against, so the
before/after figure in the chapter is a measurement rather than a claim.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Deviation:
    """One record of the S6-BRAND-001 deviation list (mock)."""

    id: str
    title: str
    measured: str
    severity: str
    affected: str


@dataclass(frozen=True)
class Change:
    """One row of the before/after table."""

    n: int
    title: str
    before: str
    after: str
    measure_bg: str | None
    reason: str
    deviations: tuple[str, ...]
    pages: str
    metric: str = "contrast"


DEVIATIONS: tuple[Deviation, ...] = (
    Deviation("BRAND6-DEV-CLR-001", "主色压在主色浅底上未达 AA", "旧主色文字在 #E8F0FA 上 4.42:1（要求 4.5:1）", "高", "登录页、会员列表"),
    Deviation("BRAND6-DEV-CLR-002", "辅助色按钮上的白字对比不足", "白字 3.26:1（要求 4.5:1）", "高", "入会申请表单、活动横幅"),
    Deviation("BRAND6-DEV-CLR-003", "中性色阶不足，分隔线层级粘连，且没有能达 3:1 的边界色", "分隔线 1.15:1（非文字 3:1 未达）", "中", "管理控制台全部页面、表格组件"),
    Deviation("BRAND6-DEV-CLR-004", "二级文字过浅，与正文难以区分", "3.61:1（要求 4.5:1）", "高", "会员列表、详情页"),
    Deviation("BRAND6-DEV-CLR-005", "未定义三级文字，各页面自选灰度", "未定义（页面间 #999~#BBB 混用）", "中", "全站图注、时间戳"),
    Deviation("BRAND6-DEV-CLR-006", "禁用文字被用在正文位置", "正文位置 1.80:1", "高", "入会申请表单、设置页"),
    Deviation("BRAND6-DEV-CLR-007", "成功色过亮，浅底上读不出", "成功色压在浅底上 3.01:1（要求 4.5:1）", "高", "入会完成、结算状态徽标"),
    Deviation("BRAND6-DEV-CLR-008", "警告色对比不足", "警告色压在浅底上 2.40:1（要求 4.5:1）", "高", "管理控制台通知、结算延迟提示"),
    Deviation("BRAND6-DEV-CLR-009", "错误色对比不足", "错误色压在浅底上 3.89:1（要求 4.5:1）", "高", "表单校验提示、支付失败提示"),
    Deviation("BRAND6-DEV-CLR-010", "未定义信息色，随意借用主色", "未定义", "中", "通知中心、帮助横幅"),
    Deviation("BRAND6-DEV-CLR-011", "缺少状态徽标底色，徽标显示为灰块", "无底色 token", "中", "结算状态、会员等级徽标"),
    Deviation("BRAND6-DEV-CLR-012", "数据可视化 6 色在红绿色盲下有两组不可分辨", "色盲下相邻 ΔE00 最小 6.8", "高", "数据看板图表"),
    Deviation("BRAND6-DEV-CLR-013", "缺少连续色阶，热力图随意取渐变", "未定义", "中", "数据看板热力图"),
    Deviation("BRAND6-DEV-CLR-014", "缺少深色底配色，驾驶舱大屏对比崩塌", "复用浅色板（多处低于 2.0:1）", "高", "管理控制台驾驶舱、活动海报"),
    Deviation("BRAND6-DEV-CLR-015", "键盘焦点与品牌选中色无法区分", "焦点环与选中态同为 #1F6FC4，1.00:1", "中", "全站表单与按钮"),
    Deviation("BRAND6-DEV-CLR-016", "未定义已访问链接色，无访问痕迹", "未定义", "低", "帮助文档、知识库"),
)

CHANGES: tuple[Change, ...] = (
    Change(
        1,
        "主色重定",
        "color.brand.primary #1F6FC4",
        "color.brand.primary #12539E",
        "#FFFFFF",
        "旧主色在浅底上只有 4.42:1、白字按钮 5.08:1，压到同时满足浅底文字与白字按钮的深度",
        ("BRAND6-DEV-CLR-001",),
        "登录页 · 会员列表 · 主按钮",
    ),
    Change(
        2,
        "新增主色按下态",
        "未定义",
        "color.brand.primary-strong #0B3B78",
        "#FFFFFF",
        "按下与悬停态固定为可分辨的更深一档",
        ("BRAND6-DEV-CLR-001",),
        "全站按钮",
    ),
    Change(
        3,
        "新增主色浅底",
        "未定义",
        "color.brand.primary-soft #E8F0FA",
        "#12539E",
        "选中行与标签底色单独成 token，主色文字压在浅底上仍需可读",
        ("BRAND6-DEV-CLR-001",),
        "会员列表 · 标签页",
    ),
    Change(
        4,
        "辅助色重定",
        "color.brand.secondary #13A08B",
        "color.brand.secondary #0F7B6C",
        "#FFFFFF",
        "次级按钮上的白字需达到 AA，因此加深",
        ("BRAND6-DEV-CLR-002",),
        "入会申请表单 · 活动横幅",
    ),
    Change(
        5,
        "新增辅助色浅底",
        "未定义",
        "color.brand.secondary-soft #E9F5F2",
        "#0F7B6C",
        "次级徽标的浅底固定为 token",
        ("BRAND6-DEV-CLR-011",),
        "徽标 · 摘要卡",
    ),
    Change(
        6,
        "新增强调色",
        "未定义",
        "color.brand.accent #B34A15",
        "#FFFFFF",
        "把「新」标记上随手用的橙色定为强调色（加深到浅底上也能读），并限定使用范围",
        ("BRAND6-DEV-CLR-001",),
        "新标记 · 活动条",
    ),
    Change(
        7,
        "中性色阶 7 档 → 11 档，并新增可见边界色",
        "neutral 100~700（7 档，最深的边界色 #EDEFF2）",
        "color.neutral.0~900（11 档）+ color.border.strong #74808D",
        "#FFFFFF",
        "发丝分隔线只作装饰（1.30:1），必须可见的边界改用 border.strong 的 4.02:1；中间档补出层级",
        ("BRAND6-DEV-CLR-003",),
        "管理控制台全站 · 表格 · 表单",
    ),
    Change(
        8,
        "二级文字重定",
        "color.text.secondary #7C8894",
        "color.text.secondary #55616E",
        "#FFFFFF",
        "补充信息放在正文位置也要读得清，因此加深",
        ("BRAND6-DEV-CLR-004",),
        "会员列表 · 详情页",
    ),
    Change(
        9,
        "新增三级文字并限定范围",
        "未定义（页面自选灰度）",
        "color.text.tertiary #6B7684",
        "#FFFFFF",
        "图注与时间戳专用 token，仅允许在 canvas 上使用",
        ("BRAND6-DEV-CLR-005",),
        "全站图注 · 时间戳",
    ),
    Change(
        10,
        "禁用文字重定并禁止正文使用",
        "color.text.disabled #B9C2CC",
        "color.text.disabled #9AA5B1",
        "#FFFFFF",
        "禁止在正文使用禁用色，剩余用法（禁用按钮）提高可读性",
        ("BRAND6-DEV-CLR-006",),
        "入会申请表单 · 设置页",
    ),
    Change(
        11,
        "功能色四色重定",
        "success #2E9E5B · warning #E08A00 · error #D93A32 · info 未定义",
        "success #157347 · warning #8A5300 · error #B3261E · info #12539E",
        "#FFFFFF",
        "状态文案要在白底上达到 AA，四色按同一原则重定（下表以成功色为例）",
        ("BRAND6-DEV-CLR-007", "BRAND6-DEV-CLR-008", "BRAND6-DEV-CLR-009", "BRAND6-DEV-CLR-010"),
        "入会完成 · 管理控制台通知 · 表单校验提示",
    ),
    Change(
        12,
        "新增功能色浅底 4 种",
        "无底色 token",
        "success-soft #E7F4EC · warning-soft #FDF1DC · error-soft #FBE9E7 · info-soft #E8F0FA",
        "#157347",
        "状态徽标显示为灰块的问题用底色 token 解决（下表以成功徽标为例）",
        ("BRAND6-DEV-CLR-011",),
        "结算状态徽标 · 会员等级徽标",
    ),
    Change(
        13,
        "新增链接与已访问链接色",
        "与正文同色 #131A22",
        "link #0B4C93 · link-visited #5B3A8E",
        "#FFFFFF",
        "链接与正文区分，并显示访问痕迹",
        ("BRAND6-DEV-CLR-016",),
        "帮助文档 · 知识库",
    ),
    Change(
        14,
        "数据可视化分类色板 6 色 → 12 色",
        "6 色板（色盲下相邻 ΔE00 最小 6.8，mock 记录）",
        "12 色板（顺序重排：相邻与「前 8 色任意两色」均在阈值 10 以上）",
        None,
        "系列上限提到 12，并按色盲模拟重排顺序，使相邻色始终可分辨",
        ("BRAND6-DEV-CLR-012",),
        "数据看板图表 · 报表",
        "delta",
    ),
    Change(
        15,
        "新增连续色阶 7 档",
        "未定义（随意取渐变）",
        "sequential-1 ~ sequential-7（#EAF1F9 → #103C78）",
        None,
        "热力图与强度表达固定为单调亮度色阶",
        ("BRAND6-DEV-CLR-013",),
        "数据看板热力图",
        "delta",
    ),
    Change(
        16,
        "新增深色底配色",
        "复用浅色色板",
        "surface.inverse #131A22 + categorical-dark 12 色 + sequential-dark 7 色",
        "#F7F9FB",
        "驾驶舱大屏与活动海报需要深底上可读、且色盲下仍可分辨的一组色",
        ("BRAND6-DEV-CLR-014",),
        "管理控制台驾驶舱 · 活动海报",
    ),
    Change(
        17,
        "新增焦点环色",
        "与选中态同为主色 #1F6FC4",
        "color.border.focus #0F5FC0",
        "#FFFFFF",
        "键盘焦点与选中态区分，并规定 2px 外描边",
        ("BRAND6-DEV-CLR-015",),
        "全站表单与按钮",
    ),
)
