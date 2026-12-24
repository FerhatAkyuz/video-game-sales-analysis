"""Türkçe sayı biçimlendirme (ondalık virgül, binlik nokta, yüzde işareti başta)."""
from __future__ import annotations


def tr_num(x: float, digits: int = 0) -> str:
    s = f"{x:,.{digits}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def tr_pct(x: float, digits: int = 0) -> str:
    return "%" + tr_num(x * 100, digits)
