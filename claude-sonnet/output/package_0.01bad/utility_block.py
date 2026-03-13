#*utility_block.py*
#*============================================================*
#*Хозблок 5×4 м в северо-восточном углу навеса*
#*Каркас — профильная труба 80×80×3 мм*
#*Обшивка — профнастил С8 толщиной 0.5 мм (снаружи)*
#*============================================================*

import FreeCAD as App
import Part
import math
from constants import *
from geometry import (vec, make_square_tube, make_rect_tube,
                      make_inclined_beam, add_shape_to_doc,
                      column_height)


COLOR_UB_FRAME    = (0.65, 0.65, 0.70)
COLOR_UB_WALL     = (0.80, 0.78, 0.72)   # бежевый профнастил
COLOR_UB_DOOR     = (0.55, 0.45, 0.35)   # коричневая дверь
COLOR_UB_WINDOW   = (0.70, 0.85, 0.95)   # голубоватое стекло

#*Параметры каркаса хозблока*
UB_FRAME_SIZE = 80    # мм, сторона профтрубы
UB_FRAME_T    =  3    # мм, толщина стенки


def _ub_corner_z(x: float, y: float) -> float:
    """Высота угла хозблока по уклону кровли навеса."""
    return column_height(y)


def build_ub_frame(doc: App.Document) -> None:
    """
    Каркас хозблока: угловые стойки + горизонтальные ригели.
    """
    # Углы хозблока в глобальных координатах
    corners = [
        (UB_X_WEST,  UB_Y_SOUTH, "UB_C_SW"),
        (UB_X_EAST,  UB_Y_SOUTH, "UB_C_SE"),
        (UB_X_WEST,  UB_Y_NORTH, "UB_C_NW"),
        (UB_X_EAST,  UB_Y_NORTH, "UB_C_NE"),
    ]

    z_base = PILE_ABOVE_GROUND + GROUT_THICKNESS   # 170 мм

    # --- Угловые стойки ---
    for (cx, cy, lbl) in corners:
        h = _ub_corner_z(cx, cy) - z_base
        origin = vec(cx - UB_FRAME_SIZE/2,
                     cy - UB_FRAME_SIZE/2,
                     z_base)
        col = make_square_tube(UB_FRAME_SIZE, UB_FRAME_T,
                               h, origin)
        add_shape_to_doc(doc, col, lbl, COLOR_UB_FRAME)

    # --- Горизонтальные ригели по верху ---
    rig_segs = [
        # Южная стена хозблока
        (vec(UB_X_WEST,  UB_Y_SOUTH,
             _ub_corner_z(UB_X_WEST,  UB_Y_SOUTH)),
         vec(UB_X_EAST,  UB_Y_SOUTH,
             _ub_corner_z(UB_X_EAST,  UB_Y_SOUTH)),
         "UB_R_S"),
        # Северная стена
        (vec(UB_X_WEST,  UB_Y_NORTH,
             _ub_corner_z(UB_X_WEST,  UB_Y_NORTH)),
         vec(UB_X_EAST,  UB_Y_NORTH,
             _ub_corner_z(UB_X_EAST,  UB_Y_NORTH)),
         "UB_R_N"),
        # Западная стена хозблока
        (vec(UB_X_WEST,  UB_Y_SOUTH,
             _ub_corner_z(UB_X_WEST,  UB_Y_SOUTH)),
         vec(UB_X_WEST,  UB_Y_NORTH,
             _ub_corner_z(UB_X_WEST,  UB_Y_NORTH)),
         "UB_R_W"),
        # Восточная стена (совмещена с навесом)
        (vec(UB_X_EAST,  UB_Y_SOUTH,
             _ub_corner_z(UB_X_EAST,  UB_Y_SOUTH)),
         vec(UB_X_EAST,  UB_Y_NORTH,
             _ub_corner_z(UB_X_EAST,  UB_Y_NORTH)),
         "UB_R_E"),
    ]

    for (pt1, pt2, lbl) in rig_segs:
        try:
            rig = make_inclined_beam(
                pt1, pt2,
                UB_FRAME_SIZE, UB_FRAME_SIZE, UB_FRAME_T)
            add_shape_to_doc(doc, rig, lbl, COLOR_UB_FRAME)
        except Exception as e:
            print(f"[utility_block] Ригель {lbl}: {e}")

    # --- Промежуточные стойки южной стены (обрамление проёмов) ---
    _build_south_wall_framing(doc, z_base)

    print("[utility_block] Каркас хозблока построен")


def _build_south_wall_framing(doc: App.Document,
                               z_base: float) -> None:
    """
    Обрамление проёмов южной стены хозблока.
    Локальная ось X: 0 = UB_X_WEST = 7000 мм.
    """
    y  = UB_Y_SOUTH   # 3000 мм от юга навеса
    z_top = _ub_corner_z(UB_X_WEST, y)

    # Стойки обрамления в глобальных X
    frame_x = [
        UB_X_WEST + UB_WIN1_X1,   # левая стойка окна 1
        UB_X_WEST + UB_WIN1_X2,   # правая стойка окна 1
        UB_X_WEST + UB_DOOR_X1,   # левая стойка двери
        UB_X_WEST + UB_DOOR_X2,   # правая стойка двери
    ]

    for i, fx in enumerate(frame_x):
        h = z_top - z_base
        origin = vec(fx - UB_FRAME_SIZE/2,
                     y  - UB_FRAME_SIZE/2,
                     z_base)
        stud = make_square_tube(UB_FRAME_SIZE, UB_FRAME_T,
                                h, origin)
        add_shape_to_doc(doc, stud,
                         f"UB_SW_STUD_{i+1}",
                         COLOR_UB_FRAME)

    # Перемычки над проёмами
    _add_lintel(doc, y, z_base,
                UB_X_WEST + UB_WIN1_X1,
                UB_X_WEST + UB_WIN1_X2,
                UB_WIN1_Z2, "UB_LIN_W1")

    _add_lintel(doc, y, z_base,
                UB_X_WEST + UB_DOOR_X1,
                UB_X_WEST + UB_DOOR_X2,
                UB_DOOR_Z2, "UB_LIN_DOOR")


def _add_lintel(doc: App.Document,
                y: float, z_base: float,
                x1: float, x2: float,
                z_lintel: float,
                label: str) -> None:
    """
    Перемычка над проёмом: горизонтальная балка 80×80×3 мм.
    """
    length = x2 - x1
    origin = vec(x1,
                 y - UB_FRAME_SIZE / 2,
                 z_base + z_lintel)
    lintel = make_square_tube(UB_FRAME_SIZE, UB_FRAME_T,
                              length,
                              vec(0, 0, 0))
    # Перемычка горизонтальная вдоль X
    lintel_box = Part.makeBox(
        length,
        UB_FRAME_SIZE,
        UB_FRAME_SIZE,
        vec(x1,
            y - UB_FRAME_SIZE / 2,
            z_base + z_lintel))
    inner = Part.makeBox(
        length,
        UB_FRAME_SIZE - 2 * UB_FRAME_T,
        UB_FRAME_SIZE - 2 * UB_FRAME_T,
        vec(x1,
            y - UB_FRAME_SIZE / 2 + UB_FRAME_T,
            z_base + z_lintel + UB_FRAME_T))
    lintel_shape = lintel_box.cut(inner)
    add_shape_to_doc(doc, lintel_shape, label, COLOR_UB_FRAME)


def _make_wall_panel(x1: float, x2: float,
                     y:  float,
                     z1: float, z2: float,
                     thickness: float,
                     label: str,
                     color: tuple) -> Part.Shape:
    """
    Панель стены (профнастил) как тонкая пластина.
    Ориентация: вдоль X, нормаль вдоль Y.
    """
    panel = Part.makeBox(
        x2 - x1,
        thickness,
        z2 - z1,
        vec(x1,
            y - thickness / 2,
            z1))
    return panel


def _make_wall_panel_y(y1: float, y2: float,
                       x:  float,
                       z1: float, z2: float,
                       thickness: float,
                       label: str,
                       color: tuple) -> Part.Shape:
    """
    Панель стены вдоль Y, нормаль вдоль X.
    """
    panel = Part.makeBox(
        thickness,
        y2 - y1,
        z2 - z1,
        vec(x - thickness / 2,
            y1,
            z1))
    return panel


def build_ub_walls(doc: App.Document) -> None:
    """
    Обшивка стен хозблока профнастилом С8 (толщина 0.5 мм).
    Южная стена — с проёмами (окно + дверь + фрамуга).
    Западная, восточная, северная — глухие.
    """
    PANEL_T  = 0.5    # мм, профнастил
    z_base   = PILE_ABOVE_GROUND + GROUT_THICKNESS   # 170 мм

    y_south = UB_Y_SOUTH   # 3000 мм
    y_north = UB_Y_NORTH   # 7000 мм
    x_west  = UB_X_WEST    # 7000 мм
    x_east  = UB_X_EAST    # 12000 мм

    z_top_sw = _ub_corner_z(x_west, y_south)
    z_top_nw = _ub_corner_z(x_west, y_north)

    # --------------------------------------------------------
    # ЮЖНАЯ СТЕНА (y = y_south)
    # Секции между стойками с вырезами под проёмы
    # --------------------------------------------------------
    south_sections = [
        # (x_from, x_to, z_from, z_to, label)
        # Левая глухая секция (0 → WIN1_X1)
        (x_west,
         x_west + UB_WIN1_X1,
         z_base,
         z_top_sw,
         "UB_SW_L"),

        # Под окном 1 (WIN1_X1 → WIN1_X2, z_base → WIN1_Z1)
        (x_west + UB_WIN1_X1,
         x_west + UB_WIN1_X2,
         z_base,
         z_base + UB_WIN1_Z1,
         "UB_SW_BW1"),

        # Над окном 1 (WIN1_X1 → WIN1_X2, WIN1_Z2 → top)
        (x_west + UB_WIN1_X1,
         x_west + UB_WIN1_X2,
         z_base + UB_WIN1_Z2,
         z_top_sw,
         "UB_SW_AW1"),

        # Секция между окном 1 и дверью (WIN1_X2 → DOOR_X1)
        (x_west + UB_WIN1_X2,
         x_west + UB_DOOR_X1,
         z_base,
         z_top_sw,
         "UB_SW_M"),

        # Над дверью (DOOR_X1 → DOOR_X2, DOOR_Z2 → top)
        (x_west + UB_DOOR_X1,
         x_west + UB_DOOR_X2,
         z_base + UB_DOOR_Z2,
         z_top_sw,
         "UB_SW_AD"),

        # Правая секция (DOOR_X2 → UB_LENGTH)
        (x_west + UB_DOOR_X2,
         x_east,
         z_base,
         z_top_sw,
         "UB_SW_R"),
    ]

    for (sx1, sx2, sz1, sz2, slbl) in south_sections:
        if sx2 <= sx1 or sz2 <= sz1:
            continue
        panel = _make_wall_panel(
            sx1, sx2, y_south, sz1, sz2,
            PANEL_T, slbl, COLOR_UB_WALL)
        add_shape_to_doc(doc, panel, slbl, COLOR_UB_WALL)

    # --------------------------------------------------------
    # ОКНО 1 (южная стена)
    # --------------------------------------------------------
    win1 = _make_wall_panel(
        x_west + UB_WIN1_X1,
        x_west + UB_WIN1_X2,
        y_south,
        z_base + UB_WIN1_Z1,
        z_base + UB_WIN1_Z2,
        4.0,   # мм, стеклопакет
        "UB_WIN1",
        COLOR_UB_WINDOW)
    add_shape_to_doc(doc, win1, "UB_WIN1", COLOR_UB_WINDOW)

    # --------------------------------------------------------
    # ДВЕРЬ (южная стена)
    # --------------------------------------------------------
    door = _make_wall_panel(
        x_west + UB_DOOR_X1,
        x_west + UB_DOOR_X2,
        y_south,
        z_base + UB_DOOR_Z1,
        z_base + UB_DOOR_Z2,
        40.0,  # мм, дверное полотно
        "UB_DOOR",
        COLOR_UB_DOOR)
    add_shape_to_doc(doc, door, "UB_DOOR", COLOR_UB_DOOR)

    # --------------------------------------------------------
    # ФРАМУГА над дверью (WIN2)
    # --------------------------------------------------------
    win2 = _make_wall_panel(
        x_west + UB_WIN2_X1,
        x_west + UB_WIN2_X2,
        y_south,
        z_base + UB_WIN2_Z1,
        z_base + UB_WIN2_Z2,
        4.0,
        "UB_WIN2",
        COLOR_UB_WINDOW)
    add_shape_to_doc(doc, win2, "UB_WIN2", COLOR_UB_WINDOW)

    # --------------------------------------------------------
    # СЕВЕРНАЯ СТЕНА (y = y_north) — глухая
    # --------------------------------------------------------
    panel_n = _make_wall_panel(
        x_west, x_east,
        y_north,
        z_base, z_top_nw,
        PANEL_T, "UB_NW", COLOR_UB_WALL)
    add_shape_to_doc(doc, panel_n, "UB_NW", COLOR_UB_WALL)

    # --------------------------------------------------------
    # ЗАПАДНАЯ СТЕНА хозблока (x = x_west) — глухая
    # --------------------------------------------------------
    panel_w = _make_wall_panel_y(
        y_south, y_north,
        x_west,
        z_base, z_top_sw,
        PANEL_T, "UB_WW", COLOR_UB_WALL)
    add_shape_to_doc(doc, panel_w, "UB_WW", COLOR_UB_WALL)

    # --------------------------------------------------------
    # ВОСТОЧНАЯ СТЕНА (x = x_east) — с окном
    # --------------------------------------------------------
    east_sections = [
        # Ниже окна
        (y_south,
         y_south + UB_WIN_EAST_Y1,
         z_base,
         z_top_sw,
         "UB_EW_L"),
        # Под окном
        (y_south + UB_WIN_EAST_Y1,
         y_south + UB_WIN_EAST_Y2,
         z_base,
         z_base + UB_WIN_EAST_Z1,
         "UB_EW_BW"),
        # Над окном
        (y_south + UB_WIN_EAST_Y1,
         y_south + UB_WIN_EAST_Y2,
         z_base + UB_WIN_EAST_Z2,
         z_top_sw,
         "UB_EW_AW"),
        # Правее окна
        (y_south + UB_WIN_EAST_Y2,
         y_north,
         z_base,
         z_top_sw,
         "UB_EW_R"),
    ]

    for (ey1, ey2, ez1, ez2, elbl) in east_sections:
        if ey2 <= ey1 or ez2 <= ez1:
            continue
        panel = _make_wall_panel_y(
            ey1, ey2, x_east,
            ez1, ez2,
            PANEL_T, elbl, COLOR_UB_WALL)
        add_shape_to_doc(doc, panel, elbl, COLOR_UB_WALL)

    # Окно восточной стены
    win_e = _make_wall_panel_y(
        y_south + UB_WIN_EAST_Y1,
        y_south + UB_WIN_EAST_Y2,
        x_east,
        z_base + UB_WIN_EAST_Z1,
        z_base + UB_WIN_EAST_Z2,
        4.0,
        "UB_WIN_E",
        COLOR_UB_WINDOW)
    add_shape_to_doc(doc, win_e, "UB_WIN_E", COLOR_UB_WINDOW)

    print("[utility_block] Стены хозблока построены")


def build_utility_block(doc: App.Document) -> None:
    """Построить хозблок целиком."""
    build_ub_frame(doc)
    build_ub_walls(doc)
    print("[utility_block] Хозблок построен")
