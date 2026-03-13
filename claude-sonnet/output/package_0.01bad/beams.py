# beams.py
# ============================================================
# Обвязочные балки и прогоны
# Балки — 120×60×4 мм (горизонтальные, по верху стоек)
# Прогоны — 80×60×3 мм (наклонные, вдоль ската)
# ============================================================

import FreeCAD as App
import Part
import math
from constants import *
from geometry import (vec, make_rect_tube, make_inclined_beam,
                      add_shape_to_doc, column_height)


COLOR_BEAM   = (0.65, 0.68, 0.72)
COLOR_PURLIN = (0.60, 0.63, 0.68)


def _top_z(y: float) -> float:
    """Z верха стойки = column_height(y)."""
    return column_height(y)


# ------------------------------------------------------------
# 1. ОБВЯЗОЧНЫЕ БАЛКИ (ригели по периметру и внутренние)
# ------------------------------------------------------------

def _beam_segments() -> list:
    """
    Вернуть список сегментов балок:
    [(pt1, pt2, label), ...]
    pt1, pt2 — App.Vector
    """
    segs = []

    # --- Южная обвязка (y=0, от x=0 до x=12000) ---
    y = 0
    z = _top_z(y)
    segs.append((
        vec(0,     y, z),
        vec(12000, y, z),
        "B_south"
    ))

    # --- Северная обвязка (y=7000) ---
    y = 7000
    z = _top_z(y)
    segs.append((
        vec(0,     y, z),
        vec(12000, y, z),
        "B_north"
    ))

    # --- Западная обвязка (x=0, от y=0 до y=7000, наклонная) ---
    segs.append((
        vec(0, 0,    _top_z(0)),
        vec(0, 7000, _top_z(7000)),
        "B_west"
    ))

    # --- Восточная обвязка (x=12000) ---
    segs.append((
        vec(12000, 0,    _top_z(0)),
        vec(12000, 7000, _top_z(7000)),
        "B_east"
    ))

    # --- Промежуточная балка по y=3500 (W1→E1) ---
    y = 3500
    segs.append((
        vec(0,     y, _top_z(y)),
        vec(12000, y, _top_z(y)),
        "B_mid"
    ))

    # --- Поперечные балки (Ю-С) по x=0, 6000, 12000 ---
    for x, lbl in [(0, "B_xw"), (6000, "B_xc"), (12000, "B_xe")]:
        segs.append((
            vec(x, 0,    _top_z(0)),
            vec(x, 7000, _top_z(7000)),
            lbl
        ))

    return segs


def build_beams(doc: App.Document) -> None:
    """Построить все обвязочные балки."""
    segs = _beam_segments()

    for (pt1, pt2, label) in segs:
        try:
            beam = make_inclined_beam(
                pt1, pt2,
                BEAM_W, BEAM_H, BEAM_T
            )
            add_shape_to_doc(doc, beam, label, COLOR_BEAM)
        except Exception as e:
            print(f"[beams] Ошибка {label}: {e}")

    print(f"[beams] Построено {len(segs)} балок")


# ------------------------------------------------------------
# 2. ПРОГОНЫ (вдоль ската, в направлении Y)
# ------------------------------------------------------------

# X-координаты прогонов
PURLIN_X_POSITIONS = [
    0,      # западный свес
    1500,   # 1-й прогон
    3000,   # 2-й
    4500,   # 3-й (конёк)
    6000,   # 4-й
    7500,   # 5-й
    9000,   # 6-й
    10500,  # 7-й
    12000,  # восточный свес
]

# Y-диапазон прогонов (с учётом свесов)
PURLIN_Y_START = -ROOF_OVERHANG    # -300 мм
PURLIN_Y_END   = CANOPY_WIDTH + ROOF_OVERHANG  # 7300 мм


def build_purlins(doc: App.Document) -> None:
    """Построить прогоны вдоль ската."""
    count = 0

    for i, px in enumerate(PURLIN_X_POSITIONS):
        # Прогон идёт от Y_START до Y_END вдоль ската
        pt1 = vec(px, PURLIN_Y_START,
                  _top_z(PURLIN_Y_START))
        pt2 = vec(px, PURLIN_Y_END,
                  _top_z(PURLIN_Y_END))

        try:
            purlin = make_inclined_beam(
                pt1, pt2,
                PURLIN_W, PURLIN_H, PURLIN_T
            )
            add_shape_to_doc(doc, purlin,
                             f"PL_{i+1:02d}",
                             COLOR_PURLIN)
            count += 1
        except Exception as e:
            print(f"[purlins] Ошибка PL_{i+1}: {e}")

    print(f"[purlins] Построено {count} прогонов")
