# roofing.py
# ============================================================
# Металлочерепица — листы 1180×2000 мм, Монтеррей
# Полезная ширина 1100 мм, нахлёст по длине 100 мм
# ============================================================

import FreeCAD as App
import Part
import math
from constants import *
from geometry import (vec, add_shape_to_doc, column_height)


COLOR_MT_MAIN  = (0.60, 0.15, 0.10)   # тёмно-красный (RAL 3009)
COLOR_MT_TRIM  = (0.55, 0.12, 0.08)   # чуть темнее для обрезков


def _make_mt_sheet(x_start: float,
                   x_width: float,
                   y_start: float,
                   y_end:   float,
                   label:   str) -> Part.Shape:
    """
    Создать лист МЧ как наклонную пластину.

    Лист лежит на плоскости кровли (наклон ROOF_ANGLE_RAD вдоль Y).
    x_start : левый край листа (мм)
    x_width : ширина листа (мм)
    y_start : начало по Y (мм, в горизонтальной проекции)
    y_end   : конец по Y (мм)
    """
    # Горизонтальная длина листа
    dy_horiz = y_end - y_start

    # Реальная длина по скату
    sheet_len = dy_horiz / math.cos(ROOF_ANGLE_RAD)

    # Создаём плоский прямоугольник в плоскости XZ
    # затем поворачиваем на угол кровли
    rect = Part.makeBox(x_width,
                        sheet_len,
                        MT_THICKNESS,
                        vec(0, 0, 0))

    # Поворот вокруг оси X на угол кровли
    rot = App.Rotation(App.Vector(1, 0, 0),
                       -math.degrees(ROOF_ANGLE_RAD))
    placement = App.Placement(
        vec(x_start,
            y_start,
            column_height(y_start)),
        rot
    )
    rect = rect.transformShape(placement.toMatrix())
    return rect


def build_roofing(doc: App.Document) -> None:
    """
    Построить листы металлочерепицы.
    Для производительности листы объединяются в полосы.
    """
    # Диапазон кровли с учётом свесов
    x0 = -ROOF_OVERHANG                          # -300 мм
    x1 =  CANOPY_LENGTH + ROOF_OVERHANG          # 12300 мм
    y0 = -ROOF_OVERHANG                          # -300 мм
    y1 =  CANOPY_WIDTH  + ROOF_OVERHANG          # 7300 мм

    total_x = x1 - x0   # 12600 мм
    total_y = y1 - y0   # 7600 мм

    # Количество рядов по ширине
    n_rows = math.ceil(total_x / MT_SHEET_USEFUL)  # 12

    # Количество листов по длине ската
    # Рабочая длина одного листа (с нахлёстом)
    work_len = MT_SHEET_LENGTH - MT_OVERLAP_END    # 1900 мм
    n_cols   = math.ceil(total_y / work_len)       # 4

    sheet_count = 0

    for row in range(n_rows):
        x_start = x0 + row * MT_SHEET_USEFUL
        x_width = min(MT_SHEET_USEFUL,
                      x1 - x_start)

        if x_width <= 0:
            break

        for col in range(n_cols):
            y_start = y0 + col * work_len
            y_end   = min(y_start + MT_SHEET_LENGTH, y1)

            if y_start >= y1:
                break

            label = f"MT_R{row+1:02d}_C{col+1:02d}"

            try:
                sheet = _make_mt_sheet(
                    x_start, x_width,
                    y_start, y_end,
                    label
                )
                color = (COLOR_MT_MAIN
                         if x_width >= MT_SHEET_USEFUL * 0.9
                         else COLOR_MT_TRIM)
                add_shape_to_doc(doc, sheet, label, color)
                sheet_count += 1
            except Exception as e:
                print(f"[roofing] Ошибка {label}: {e}")

    print(f"[roofing] Построено {sheet_count} листов МЧ "
          f"({n_rows} рядов × {n_cols} листов)")
    print(f"          Рядов по ширине: {n_rows}, "
          f"листов по длине: {n_cols}")
