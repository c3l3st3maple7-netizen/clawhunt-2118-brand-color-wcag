"""Shared fixtures: make the project importable and build once per session."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from colorlab.chapter import palette_check  # noqa: E402
from colorlab.matrix import build_matrix  # noqa: E402


@pytest.fixture(scope="session")
def cells():
    return build_matrix()


@pytest.fixture(scope="session")
def cat_checks():
    from brand.system import CATEGORICAL, CATEGORICAL_DARK

    return (
        palette_check([t.value for t in CATEGORICAL], "分类色板（浅色）"),
        palette_check([t.value for t in CATEGORICAL_DARK], "分类色板（深色）"),
    )


@pytest.fixture(scope="session")
def seq_checks():
    from brand.system import SEQUENTIAL, SEQUENTIAL_DARK

    return (
        palette_check([t.value for t in SEQUENTIAL], "连续色阶（浅色）"),
        palette_check([t.value for t in SEQUENTIAL_DARK], "连续色阶（深色）"),
    )
