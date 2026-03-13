# annotations.py
# ============================================================
# Размерные линии и текстовые аннотации (Draft API FreeCAD)
# ============================================================

import FreeCAD as App
import Draft
from constants import *
from geometry import vec, column_height


def _make_dim(doc: App.Document,
              pt1: App.Vector,
              pt2: App.Vector,
              pt_label: App.Vector,
              label: str) -> None:
    """
    Создать линейный размер между pt1 и pt2.
    pt_label — точка размерной линии (смещение).
    """
    try:
        dim = Draft.make_linear_dimension(
            pt1, pt2, pt_label)
        dim.Label = label
        if hasattr(dim, "ViewObject") and dim.ViewObject:
            dim.ViewObject.FontSize   = 200   # мм
            dim.ViewObject.ArrowSize  =  80   # мм
            dim.ViewObject.LineColor  = (0, 0, 0)
            dim.ViewObject.TextColor  = (0, 0, 0)
    except Exception as e:
        print(f"[annotations] Размер {label}: {e}")


def _make_text(doc: App.Document,
               position: App.Vector,
               text: str,
               label: str) -> None:
    """Создать текстовую аннотацию."""
    try:
        txt = Draft.make_text([text], position)
        txt.Label = label
        if hasattr(txt, "ViewObject") and txt.ViewObject:
            txt.ViewObject.FontSize  = 250   # мм
            txt.ViewObject.TextColor = (0, 0, 0)
    except Exception as e:
        print(f"[annotations] Текст {label}: {e}")


def build_annotations(doc: App.Document) -> None:
    """Построить все размерные линии и подписи."""

    offset = 800   # мм, отступ размерной линии от объекта

    # --------------------------------------------------------
    # 1. Габаритные размеры в плане
    # --------------------------------------------------------

    # Длина навеса (вдоль X, по южной стороне)
    _make_dim(doc,
              vec(0,     -offset, 0),
              vec(12000, -offset, 0),
              vec(6000,  -offset - 300, 0),
              "DIM_length_12000")

    # Ширина навеса (вдоль Y, по западной стороне)
    _make_dim(doc,
              vec(-offset, 0,    0),
              vec(-offset, 7000, 0),
              vec(-offset - 300, 3500, 0),
              "DIM_width_7000")

    # Шаг южных стоек
    _make_dim(doc,
              vec(0,    -offset * 0.6, 0),
              vec(6000, -offset * 0.6, 0),
              vec(3000, -offset * 0.6 - 200, 0),
              "DIM_south_step_6000")

    # Шаг северных стоек
    _make_dim(doc,
              vec(0,    7000 + offset * 0.6, 0),
              vec(4000, 7000 + offset * 0.6, 0),
              vec(2000, 7000 + offset * 0.6 + 200, 0),
              "DIM_north_step_4000")

    # --------------------------------------------------------
    # 2. Высотные отметки
    # --------------------------------------------------------

    # Высота южной стойки
    _make_dim(doc,
              vec(-offset * 1.5, 0, 0),
              vec(-offset * 1.5, 0, HEIGHT_SOUTH),
              vec(-offset * 1.5 - 300, 0, HEIGHT_SOUTH / 2),
              "DIM_H_south_4300")

    # Высота северной стойки
    _make_dim(doc,
              vec(-offset * 1.5, 7000, 0),
              vec(-offset * 1.5, 7000, HEIGHT_NORTH),
              vec(-offset * 1.5 - 300, 7000, HEIGHT_NORTH / 2),
              "DIM_H_north_3300")

    # --------------------------------------------------------
    # 3. Хозблок
    # --------------------------------------------------------

    # Длина хозблока
    _make_dim(doc,
              vec(UB_X_WEST, UB_Y_SOUTH - offset * 0.5, 0),
              vec(UB_X_EAST, UB_Y_SOUTH - offset * 0.5, 0),
              vec((UB_X_WEST + UB_X_EAST) / 2,
                  UB_Y_SOUTH - offset * 0.5 - 200, 0),
              "DIM_UB_length_5000")

    # Ширина хозблока
    _make_dim(doc,
              vec(UB_X_EAST + offset * 0.5, UB_Y_SOUTH, 0),
              vec(UB_X_EAST + offset * 0.5, UB_Y_NORTH, 0),
              vec(UB_X_EAST + offset * 0.5 + 200,
                  (UB_Y_SOUTH + UB_Y_NORTH) / 2, 0),
              "DIM_UB_width_4000")

    # --------------------------------------------------------
    # 4. Текстовые подписи
    # --------------------------------------------------------

    labels = [
        # (x, y, z, текст, метка)
        (6000,  -1500, 0,
         "НАВЕС 12×7 м\nSt=84 м²",
         "LBL_canopy"),

        (0,     3500,  HEIGHT_SOUTH / 2,
         "Стойка Ø100×100×4\nH=3800 мм",
         "LBL_col_W1"),

        (6000,  0,     HEIGHT_SOUTH / 2,
         "Стойка Ø100×100×4\nH=4130 мм",
         "LBL_col_S2"),

        (6000,  7000,  HEIGHT_NORTH / 2,
         "Стойка Ø100×100×4\nH=3130 мм",
         "LBL_col_N2"),

        (9500,  5000,  column_height(5000),
         "ХОЗБЛОК 5×4 м",
         "LBL_ub"),

        (6000,  3500,  HEIGHT_SOUTH + 500,
         f"Уклон кровли {ROOF_ANGLE_DEG:.1f}°\n"
         f"МЧ Монтеррей RAL3009",
         "LBL_roof"),

        (0,     -500,  -PAV_TOTAL_DEPTH / 2,
         "Брусчатка 80 мм\n+ песок 30 мм",
         "LBL_pav"),
    ]

    for (lx, ly, lz, txt, lbl) in labels:
        _make_text(doc, vec(lx, ly, lz), txt, lbl)

    # --------------------------------------------------------
    # 5. Марки свай
    # --------------------------------------------------------
    pile_labels = [
        (0,     0,    "П1 Ø108/300"),
        (6000,  0,    "П2 Ø108/350"),
        (12000, 0,    "П3 Ø108/300"),
        (0,     3500, "П4 Ø108/350"),
        (12000, 3500, "П5 Ø108/350"),
        (0,     7000, "П6 Ø108/300"),
        (4000,  7000, "П7 Ø108/300"),
        (8000,  7000, "П8 Ø108/300"),
        (12000, 7000, "П9 Ø108/300"),
    ]

    for (px, py, ptxt) in pile_labels:
        _make_text(doc,
                   vec(px + 150, py + 150, -200),
                   ptxt,
                   f"LBL_pile_{px}_{py}")

    print(f"[annotations] Построено аннотаций: "
          f"{len(labels)} текстов + "
          f"{len(pile_labels)} марок свай")
