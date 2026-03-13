# trusses.py
# ============================================================
# Стропильные фермы
# Пояса — труба 60×60×3 мм
# Раскосы — труба 40×40×3 мм
# Шаг ферм: 3000 мм (по оси X)
# ============================================================

import FreeCAD as App
import Part
import math
from constants import *
from geometry import (vec, make_square_tube, make_inclined_beam,
                      add_shape_to_doc, column_height)


COLOR_TRUSS_CHORD  = (0.55, 0.58, 0.62)
COLOR_TRUSS_WEB    = (0.50, 0.53, 0.57)

# X-позиции ферм
TRUSS_X_POSITIONS = [0, 3000, 6000, 9000, 12000]

# Параметры сечений
CHORD_SIZE  = 60    # мм, пояс 60×60×3
CHORD_T     =  3    # мм
WEB_SIZE    = 40    # мм, раскос 40×40×3
WEB_T       =  3    # мм

# Узлы фермы по Y (от конька до карниза)
# Ферма наклонная — нижний пояс горизонтальный, верхний — по уклону
# Узлы нижнего пояса: y = 0, 1750, 3500, 5250, 7000 мм
TRUSS_NODES_Y = [0, 1750, 3500, 5250, 7000]


def _truss_upper_z(y: float) -> float:
    """Z верхнего пояса фермы в точке y."""
    return column_height(y) + TRUSS_HEIGHT


def _truss_lower_z(y: float) -> float:
    """Z нижнего пояса фермы в точке y (= верху стойки)."""
    return column_height(y)


def make_truss(x: float, label: str) -> list:
    """
    Создать ферму в плоскости x=const.
    Возвращает список (shape, sublabel, color).
    """
    shapes = []
    ny = TRUSS_NODES_Y

    # --- Верхний пояс (по уклону) ---
    for i in range(len(ny) - 1):
        y1, y2 = ny[i], ny[i+1]
        pt1 = vec(x, y1, _truss_upper_z(y1))
        pt2 = vec(x, y2, _truss_upper_z(y2))
        try:
            seg = make_inclined_beam(
                pt1, pt2, CHORD_SIZE, CHORD_SIZE, CHORD_T)
            shapes.append((seg,
                           f"{label}_UC{i+1}",
                           COLOR_TRUSS_CHORD))
        except Exception as e:
            print(f"[trusses] Верхний пояс {label}_UC{i+1}: {e}")

    # --- Нижний пояс (горизонтальный с уклоном навеса) ---
    for i in range(len(ny) - 1):
        y1, y2 = ny[i], ny[i+1]
        pt1 = vec(x, y1, _truss_lower_z(y1))
        pt2 = vec(x, y2, _truss_lower_z(y2))
        try:
            seg = make_inclined_beam(
                pt1, pt2, CHORD_SIZE, CHORD_SIZE, CHORD_T)
            shapes.append((seg,
                           f"{label}_LC{i+1}",
                           COLOR_TRUSS_CHORD))
        except Exception as e:
            print(f"[trusses] Нижний пояс {label}_LC{i+1}: {e}")

    # --- Вертикальные стойки фермы ---
    for i, y in enumerate(ny):
        z_lo = _truss_lower_z(y)
        z_hi = _truss_upper_z(y)
        h    = z_hi - z_lo

        if h > 1:
            origin = vec(x - WEB_SIZE/2,
                         y - WEB_SIZE/2,
                         z_lo)
            try:
                vert = make_square_tube(
                    WEB_SIZE, WEB_T, h, origin)
                shapes.append((vert,
                               f"{label}_V{i+1}",
                               COLOR_TRUSS_WEB))
            except Exception as e:
                print(f"[trusses] Стойка {label}_V{i+1}: {e}")

    # --- Раскосы (диагонали) ---
    for i in range(len(ny) - 1):
        y1, y2 = ny[i], ny[i+1]

        # Раскос: нижний узел i → верхний узел i+1
        pt1 = vec(x, y1, _truss_lower_z(y1))
        pt2 = vec(x, y2, _truss_upper_z(y2))
        try:
            diag = make_inclined_beam(
                pt1, pt2, WEB_SIZE, WEB_SIZE, WEB_T)
            shapes.append((diag,
                           f"{label}_D{i+1}",
                           COLOR_TRUSS_WEB))
        except Exception as e:
            print(f"[trusses] Раскос {label}_D{i+1}: {e}")

    return shapes


def build_trusses(doc: App.Document) -> None:
    """Построить все фермы."""
    total = 0

    for i, tx in enumerate(TRUSS_X_POSITIONS):
        label = f"TR_{i+1:02d}"
        shapes = make_truss(tx, label)

        for (shape, sublabel, color) in shapes:
            add_shape_to_doc(doc, shape, sublabel, color)
            total += 1

    print(f"[trusses] Построено {len(TRUSS_X_POSITIONS)} ферм, "
          f"{total} элементов")
