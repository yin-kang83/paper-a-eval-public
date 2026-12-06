# -*- coding: utf-8 -*-
r"""跨平台路径的回归测试。

POSIX 只把 "/" 当路径分隔符：Path(r"data/astock\xxx.db") 在 POSIX 下会退化成
「data/ 目录下一个名字里带反斜杠的普通文件」——脚本根本找不到库，直接崩溃。
本文件锁死两条规则：脚本里的路径常量不含反斜杠，也不是某台机器的绝对路径。
"""
import re
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
LITERAL = re.compile(r'Path\(\s*r?"([^"]*)"')
DRIVE = re.compile(r"^[A-Za-z]:")


def _literals():
    """扫出 scripts/ 下所有 Path("...") 形式的路径常量。"""
    for p in sorted(SCRIPTS.glob("*.py")):
        text = p.read_text(encoding="utf-8")
        for m in LITERAL.finditer(text):
            yield p, m.group(1)


def test_no_backslash_in_path_literals():
    offenders = [f"{p.name}: {lit}" for p, lit in _literals() if "\\" in lit]
    assert not offenders, "路径常量里不能有反斜杠（POSIX 下不成立）:\n" + "\n".join(offenders)


def test_no_machine_absolute_paths():
    offenders = [f"{p.name}: {lit}" for p, lit in _literals()
                 if DRIVE.match(lit) or lit.startswith("/")]
    assert not offenders, "路径常量不得写死某台机器的绝对路径:\n" + "\n".join(offenders)


def test_relative_paths_are_posix_identical():
    bad = [f"{p.name}: {lit}" for p, lit in _literals()
           if lit and not DRIVE.match(lit) and PurePosixPath(lit).as_posix() != lit]
    assert not bad, "路径常量必须是正斜杠相对路径:\n" + "\n".join(bad)
