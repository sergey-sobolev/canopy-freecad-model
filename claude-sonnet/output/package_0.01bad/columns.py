# columns.py
# ============================================================
# Стойки навеса — профильная труба 100×100×4 мм
# ============================================================

import FreeCAD as App
import Part
from constants import *
from geometry import (vec, make_square_tube,
                      add_shape_to_doc, column_height)


COLOR_COLUMN = (0.75, 0.75, 0.80)   # светло-серый металл

# ------------------------------------------------------------
# Позиции стоек: (x, y, label)
# Высота вычисляется через column_height(y)
# ------------------------------------------------------------
COLUMN_POSITIONS = [
    # Южная сторона
    (     0,     0, "C_S1"),
    (  6000,     0, "C_S2"),
    ( 12000,     0, "C_S3"),
    # Боковые промежуточные
    (     0,  3500, "C_W1"),
    ( 12000,  3500, "C_E1"),
    # Северная сторона
    (     0,  7000, "C_N1"),
    (  4000,  7000, "C_N2"),
    (  8000,  7000, "C_N3"),
    ( 12000,  7000, "C_N4"),
]


def make_column(x: float, y: float,
                label: str) -> Part.Shape:
    """
    Создать стойку навеса в точке (x, y).
    Нижний торец на Z = PILE_ABOVE_GROUND + GROUT_THICKNESS.
    Верхний торец на Z = column_height(y).
    """
    z_base = PILE_ABOVE_GROUND + GROUT_THICKNESS   # 150 + 20 = 170 мм
    h      = column_height(y) - z_base

    if h <= 0:
        raise ValueError(
            f"Отрицательная высота стойки {label}: h={h:.1f} мм")

    # Центрируем трубу по оси сваи
    origin = vec(x - COL_SIZE / 2,
                 y - COL_SIZE / 2,
                 z_base)

    col = make_square_tube(COL_SIZE, COL_THICKNESS, h, origin)
    return col


def build_columns(doc: App.Document) -> None:
    """Построить все стойки и добавить в документ."""

    for (cx, cy, label) in COLUMN_POSITIONS:
        col = make_column(cx, cy, label)
        add_shape_to_doc(doc, col, label, COLOR_COLUMN)

    print(f"[columns] Построено {len(COLUMN_POSITIONS)} стоек")
    _print_column_schedule()


def _print_column_schedule() -> None:
    """Вывести высоты стоек в консоль."""
    print("\n" + "="*50)
    print("  ВЫСОТЫ СТОЕК")
    print("="*50)
    print(f"  {'Марка':<8} {'X,мм':>6} {'Y,мм':>6} "
          f"{'H стойки,мм':>12}")
    print("-"*50)
    z_base = PILE_ABOVE_GROUND + GROUT_THICKNESS

    for (cx, cy, label) in COLUMN_POSITIONS:
        h = column_height(cy) - z_base
        print(f"  {label:<8} {cx:>6} {cy:>6} {h:>12.1f}")

    print("="*50 + "\n")
