# piles.py
# ============================================================
# Генерация винтовых свай
# ============================================================

import FreeCAD as App
import Part
import math
from constants import *
from geometry import (vec, make_tube, make_cylinder,
                      add_shape_to_doc, column_height)


# ------------------------------------------------------------
# Координаты всех свай (x, y) в мм
# Тип: "std" = Ø108/Ø300, "hvy" = Ø108/Ø350
# ------------------------------------------------------------
PILE_POSITIONS = [
    # (x,     y,     label,  type )
    (     0,     0, "P_S1",  "std"),
    (  6000,     0, "P_S2",  "hvy"),
    ( 12000,     0, "P_S3",  "std"),
    (     0,  3500, "P_W1",  "hvy"),
    ( 12000,  3500, "P_E1",  "hvy"),
    (     0,  7000, "P_N1",  "std"),
    (  2000,  7000, "P_N2a", "std"),
    (  4000,  7000, "P_N2",  "std"),
    (  8000,  7000, "P_N3",  "std"),
    ( 10000,  7000, "P_N3a", "std"),
    ( 12000,  7000, "P_N4",  "std"),
]

# Цвета
COLOR_PILE_SHAFT  = (0.60, 0.60, 0.65)   # серый металл
COLOR_PILE_BLADE  = (0.50, 0.50, 0.55)   # чуть темнее
COLOR_PILE_CAP    = (0.40, 0.40, 0.45)   # оголовок


def _blade_radius(pile_type: str) -> float:
    """Радиус лопасти в мм."""
    if pile_type == "hvy":
        return PILE_BLADE_HEAVY / 2
    return PILE_BLADE_STD / 2


def make_pile_shaft(x: float, y: float) -> Part.Shape:
    """
    Ствол сваи: труба Ø108×5 мм, от -PILE_LENGTH до +PILE_ABOVE_GROUND.
    Начало координат Z=0 — уровень земли.
    """
    z_bottom = -PILE_LENGTH
    height   =  PILE_LENGTH + PILE_ABOVE_GROUND
    outer_r  =  PILE_DIAMETER / 2
    inner_r  =  outer_r - PILE_WALL_THICKNESS

    origin = vec(x - outer_r, y - outer_r, z_bottom)

    # Используем цилиндрическую трубу
    shaft = make_tube(outer_r, inner_r, height,
                      vec(x, y, z_bottom))
    return shaft


def make_pile_blade(x: float, y: float,
                    pile_type: str) -> Part.Shape:
    """
    Лопасть сваи: плоский диск толщиной 6 мм на глубине -PILE_LENGTH+200.
    """
    r       = _blade_radius(pile_type)
    z_blade = -(PILE_LENGTH - 200)   # 200 мм от нижнего конца
    blade   = Part.makeCylinder(r, 6,
                                vec(x, y, z_blade),
                                App.Vector(0, 0, 1))
    # Вырезаем ствол из лопасти (лопасть — кольцо)
    shaft_hole = Part.makeCylinder(PILE_DIAMETER / 2, 6,
                                   vec(x, y, z_blade),
                                   App.Vector(0, 0, 1))
    return blade.cut(shaft_hole)


def make_pile_cap(x: float, y: float) -> Part.Shape:
    """
    Оголовок сваи: пластина 200×200×10 мм,
    центрированная по стволу, на высоте PILE_ABOVE_GROUND.
    """
    cap_size = 200
    cap_h    =  10
    z_cap    = PILE_ABOVE_GROUND
    cap = Part.makeBox(cap_size, cap_size, cap_h,
                       vec(x - cap_size/2,
                           y - cap_size/2,
                           z_cap))
    return cap


def make_pile_screw_tip(x: float, y: float) -> Part.Shape:
    """
    Конический наконечник сваи (упрощённо — конус).
    """
    r    = PILE_DIAMETER / 2
    h    = 150   # мм
    z_tip = -PILE_LENGTH
    cone = Part.makeCone(r, 0, h,
                         vec(x, y, z_tip - h),
                         App.Vector(0, 0, 1))
    return cone


def build_piles(doc: App.Document) -> None:
    """Построить все сваи и добавить в документ."""

    for (px, py, label, ptype) in PILE_POSITIONS:

        # 1. Ствол
        shaft = make_pile_shaft(px, py)
        add_shape_to_doc(doc, shaft,
                         f"{label}_shaft",
                         COLOR_PILE_SHAFT)

        # 2. Лопасть
        blade = make_pile_blade(px, py, ptype)
        add_shape_to_doc(doc, blade,
                         f"{label}_blade",
                         COLOR_PILE_BLADE)

        # 3. Наконечник
        tip = make_pile_screw_tip(px, py)
        add_shape_to_doc(doc, tip,
                         f"{label}_tip",
                         COLOR_PILE_BLADE)

        # 4. Оголовок
        cap = make_pile_cap(px, py)
        add_shape_to_doc(doc, cap,
                         f"{label}_cap",
                         COLOR_PILE_CAP)

    print(f"[piles] Построено {len(PILE_POSITIONS)} свай")
    _print_pile_schedule()


def _print_pile_schedule() -> None:
    """Вывести спецификацию свай в консоль."""
    print("\n" + "="*55)
    print("  СПЕЦИФИКАЦИЯ СВАЙ")
    print("="*55)
    print(f"  {'Марка':<8} {'X,мм':>6} {'Y,мм':>6} "
          f"{'Тип':>12} {'Нагр.,т':>8}")
    print("-"*55)

    loads = {
        "P_S1":  1.99, "P_S2":  2.93, "P_S3":  1.99,
        "P_W1":  2.62, "P_E1":  2.62,
        "P_N1":  1.42, "P_N2a": 1.85, "P_N2":  1.85,
        "P_N3":  1.85, "P_N3a": 1.85, "P_N4":  1.42,
    }
    type_str = {"std": "Ø108/Ø300/L3000",
                "hvy": "Ø108/Ø350/L3000"}

    total = 0.0
    for (px, py, label, ptype) in PILE_POSITIONS:
        load = loads.get(label, 0.0)
        total += load
        print(f"  {label:<8} {px:>6} {py:>6} "
              f"{type_str[ptype]:>15} {load:>7.2f}")

    print("-"*55)
    print(f"  {'ИТОГО':>32} {total:>7.2f} т")
    print("="*55 + "\n")
