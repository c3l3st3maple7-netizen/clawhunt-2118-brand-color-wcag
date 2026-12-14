# 干净环境复现（S6-BRAND-002）

本 PoC 不连网、不调用任何模型或外部服务：所有数字由 `brand/` 里的色值在本地算出。
下列步骤在空的 Ubuntu 22.04/24.04 或 GitHub Actions `ubuntu-latest` 上可直接跑通，
本地沙箱与 CI 用的是同一条命令。

## 1. 依赖

```sh
sudo apt-get update && sudo apt-get install -y fonts-noto-cjk   # 章节图片需要中文字体
python3 -m pip install -r requirements-dev.txt                  # pytest / ruff / mypy / pillow
npm ci                                                          # style-dictionary 4.x（package-lock.json）
```

## 2. 一键门禁

```sh
sh scripts/test.sh
```

它按顺序做四件事，任一步失败即以非 0 退出（旧版用管道接 `tee`，`sh` 只取最后一个命令的
状态，失败也会退出 0；现在改为临时文件 + 状态汇总，CI 不会再假绿）：

1. `python3 scripts/build_all.py` — 重建 token JSON（89 个）、两份对比度 CSV（225 格）、
   `cvd-checks.csv`、7 张 PNG 与 `out/brand-color-spec.svg`、`docs/color-chapter.md`、`docs/revision-diff.md`，
   并调用 Style Dictionary 产出 `build/css/colors.css`（89 条 `--color-*`，`--color-color-*` 为 0）。
2. `python3 -m ruff check .` — 0。
3. `python3 -m mypy` — 0（`colorlab`、`brand`、`scripts` 全部强制类型注解）。
4. `python3 -m pytest -v` — 127 passed.

结果写入 `docs/test-results.txt`，其中机器相关的绝对路径统一标成 `<env>/`、`<repo>/`。

## 3. 预期输出（节选）

```
tokens   : 89 colour tokens -> tokens/color.tokens.json
matrix   : 225 cells, body 108, large-only 22, forbidden 95
cvd      : categorical min adjacent dE00 24.8 (light), 10.2 (dark)
figures  : 7 PNG -> out/
chapter  : docs/color-chapter.md, docs/revision-diff.md
sdict    : ok —  / css / ✔︎ build/css/colors.css
...
127 passed
```

## 4. 单独复核某个数字

```sh
python3 - <<'PY'
from colorlab.wcag import contrast_ratio, format_ratio
from colorlab.chapter import pairwise_min
from brand.system import categorical
print(format_ratio(contrast_ratio('#FFFFFF', '#12539E')))   # 7.61:1（向下取两位）
print(round(pairwise_min(categorical(), 8), 1))              # 前 8 色任意两色的最小 ΔE00
PY
```

## 5. 复现的边界（诚实说明）

- 图片是 Pillow 现画的示意图，不是 Figma 导出；换 Pillow 版本 PNG 字节可能不同，
  但 CSV / Markdown / token JSON 是确定性的（CI 用 `git diff --exit-code` 校验这三类）。
- 偏差记录 `BRAND6-DEV-CLR-001…016` 是 mock（S6-BRAND-001 未交付），
  对照表中 ΔE00 的「修订前 6.8」来自该 mock 记录，不能作为对旧色板的实测。
- 字体缺失时 `colorlab/images.py` 直接报错，不会静默画成方框。
