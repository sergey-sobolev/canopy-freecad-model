# walls_dpk.py
# ============================================================
# Обшивка ДПК 135×20×4000 мм
# Зоны: западная стена (x=0, y: 0→3500)
#        северная стена (y=7000, x: 0→8000)
# ============================================================

import FreeCAD as App
import Part
import math
from constants import *
from geometry import (vec, add_shape_to_doc, column_height)


COLOR_DPK = (0.35, 0.22, 0.12)   # тёмно-коричневый


def _make_dpk_board_horizontal(
        x1: float, x2: float,
        y:  float,
        z:  float,
        label: str) -> Part.Shape:
    """
    Горизонтальная доска ДПК вдоль оси X.
    Доска: длина (x2-x1) × ширина DPK_THICKNESS × высота DPK_WIDTH.
    """
    length = x2 - x1
    board  = Part.makeBox(length,
                          DPK_THICKNESS,
                          DPK_WIDTH,
                          vec(x1,
                              y - DPK_THICKNESS / 2,
                              z))
    return board


def _make_dpk_board_along_y(
        y1: float, y2: float,
        x:  float,
        z:  float,
        label: str) -> Part.Shape:
    """
    Горизонтальная доска ДПК вдоль оси Y.
    """
    length = y2 - y1
    board  = Part.makeBox(DPK_THICKNESS,
                          length,
                          DPK_WIDTH,
                          vec(x - DPK_THICKNESS / 2,
                              y1,
                              z))
    return board


def build_west_wall_dpk(doc: App.Document) -> None:
    """
    Западная стена ДПК: x=0, y: 0→3500 мм.
    Высота от DPK_BOTTOM_OFFSET до верха стойки W1.
    """
    x = 0
    y_from = DPK_ZONE_WEST_Y_FROM   # 0
    y_to   = DPK_ZONE_WEST_Y_TO     # 3500

    # Высота обшивки: от 70 мм до высоты стойки W1 (3800 мм)
    z_bottom = DPK_BOTTOM_OFFSET                    # 70 мм
    z_top    = column_height(MID_Y)                 # 3800 мм
    wall_h   = z_top - z_bottom                     # 3730 мм

    n_boards = math.floor(wall_h / (DPK_WIDTH + DPK_GAP))
    count    = 0

    for i in range(n_boards):
        z = z_bottom + i * (DPK_WIDTH + DPK_GAP)

        if z + DPK_WIDTH > z_top:
            break

        label = f"DPK_W_{i+1:03d}"
        board = _make_dpk_board_along_y(
            y_from, y_to, x, z, label)
        add_shape_to_doc(doc, board, label, COLOR_DPK)
        count += 1

    print(f"[walls_dpk] Западная стена: {count} досок ДПК")


def build_north_wall_dpk(doc: App.Document) -> None:
    """
    Северная стена ДПК: y=7000, x: 0→8000 мм.
    Высота от DPK_BOTTOM_OFFSET до верха северных стоек (3300 мм).
    """
    y      = DPK_ZONE_NORTH_Y        # 7000
    x_from = DPK_ZONE_NORTH_X_FROM   # 0
    x_to   = DPK_ZONE_NORTH_X_TO     # 8000

    z_bottom = DPK_BOTTOM_OFFSET
    z_top    = column_height(y)       # 3300 мм
    wall_h   = z_top - z_bottom       # 3230 мм

    n_boards = math.floor(wall_h / (DPK_WIDTH + DPK_GAP))
    count    = 0

    for i in range(n_boards):
        z = z_bottom + i * (DPK_WIDTH + DPK_GAP)

        if z + DPK_WIDTH > z_top:
            break

        label = f"DPK_N_{i+1:03d}"
        board = _make_dpk_board_horizontal(
            x_from, x_to, y, z, label)
        add_shape_to_doc(doc, board, label, COLOR_DPK)
        count += 1

    print(f"[walls_dpk] Северная стена: {count} досок ДПК")


def build_dpk_walls(doc: App.Document) -> None:
    """Построить все стены ДПК."""
    build_west_wall_dpk(doc)
    build_north_wall_dpk(doc)
