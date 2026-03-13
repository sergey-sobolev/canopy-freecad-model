# pavement.py
# ============================================================
# Брусчатка и подготовка основания
# Брусчатка 80 мм + песчаная подготовка 30 мм
# Зона: весь периметр навеса 12×7 м
# ============================================================

import FreeCAD as App
import Part
from constants import *
from geometry import (vec, add_shape_to_doc)


COLOR_PAVEMENT   = (0.45, 0.42, 0.40)   # тёмно-серый гранит
COLOR_SAND_BED   = (0.85, 0.78, 0.55)   # песок
COLOR_BORDER     = (0.35, 0.33, 0.30)   # бордюр


def build_pavement(doc: App.Document) -> None:
    """
    Построить брусчатку и песчаную подготовку.
    Z=0 — уровень земли.
    Брусчатка: Z = -PAV_TOTAL_DEPTH → -PAV_SAND_BED
    Песок:     Z = -PAV_TOTAL_DEPTH → -PAV_TOTAL_DEPTH + PAV_SAND_BED
    """
    # Границы зоны мощения (совпадают с периметром навеса)
    x0 = 0
    x1 = CANOPY_LENGTH    # 12000 мм
    y0 = 0
    y1 = CANOPY_WIDTH     # 7000 мм

    # --------------------------------------------------------
    # 1. Песчаная подготовка
    # --------------------------------------------------------
    z_sand_bot = -PAV_TOTAL_DEPTH                    # -110 мм
    z_sand_top = -PAV_TOTAL_DEPTH + PAV_SAND_BED     # -80 мм

    sand = Part.makeBox(
        x1 - x0,
        y1 - y0,
        PAV_SAND_BED,
        vec(x0, y0, z_sand_bot))
    add_shape_to_doc(doc, sand, "PAV_sand_bed", COLOR_SAND_BED)

    # --------------------------------------------------------
    # 2. Брусчатка (единая плита для производительности)
    # --------------------------------------------------------
    z_pav_bot = -PAV_SAND_BED - PAV_THICKNESS        # -110 мм
    z_pav_top = -PAV_SAND_BED                        # -30 мм

    pav = Part.makeBox(
        x1 - x0,
        y1 - y0,
        PAV_THICKNESS,
        vec(x0, y0, z_pav_bot))
    add_shape_to_doc(doc, pav, "PAV_pavement", COLOR_PAVEMENT)

    # --------------------------------------------------------
    # 3. Бордюрный камень по периметру (100×200×1000 мм)
    # --------------------------------------------------------
    _build_border(doc, x0, x1, y0, y1, z_sand_bot)

    # --------------------------------------------------------
    # 4. Разметка швов (упрощённо — сетка линий не строится,
    #    только вывод в консоль)
    # --------------------------------------------------------
    brick_w  = 100   # мм
    brick_l  = 200   # мм
    n_x = (x1 - x0) // brick_l
    n_y = (y1 - y0) // brick_w
    total_bricks = int(n_x * n_y)

    print(f"[pavement] Брусчатка: {n_x}×{n_y} = "
          f"{total_bricks} шт. (100×200 мм)")
    print(f"[pavement] Площадь мощения: "
          f"{(x1-x0)/1000:.1f}×{(y1-y0)/1000:.1f} = "
          f"{(x1-x0)*(y1-y0)/1e6:.1f} м²")
    print(f"[pavement] Глубина конструкции: "
          f"{PAV_TOTAL_DEPTH} мм "
          f"(брусчатка {PAV_THICKNESS} + песок {PAV_SAND_BED})")


def _build_border(doc: App.Document,
                  x0: float, x1: float,
                  y0: float, y1: float,
                  z_bot: float) -> None:
    """
    Бордюрный камень по периметру зоны мощения.
    Сечение: 100 мм (ширина) × 200 мм (высота).
    """
    bw = 100   # ширина бордюра
    bh = 200   # высота бордюра

    borders = [
        # (x_start, y_start, dx, dy, label)
        # Южная сторона
        (x0,      y0 - bw, x1 - x0, bw, "PAV_brd_S"),
        # Северная сторона
        (x0,      y1,      x1 - x0, bw, "PAV_brd_N"),
        # Западная сторона
        (x0 - bw, y0,      bw, y1 - y0, "PAV_brd_W"),
        # Восточная сторона
        (x1,      y0,      bw, y1 - y0, "PAV_brd_E"),
    ]

    for (bx, by, bdx, bdy, blbl) in borders:
        border = Part.makeBox(bdx, bdy, bh,
                              vec(bx, by, z_bot))
        add_shape_to_doc(doc, border, blbl, COLOR_BORDER)

    print(f"[pavement] Бордюрный камень: 4 секции")
