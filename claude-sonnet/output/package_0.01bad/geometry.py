# geometry.py
# ============================================================
# Базовые геометрические утилиты для FreeCAD
# ============================================================

import FreeCAD as App
import Part
import math
from constants import *


def vec(x: float, y: float, z: float) -> App.Vector:
    """Создать вектор FreeCAD (координаты в мм)."""
    return App.Vector(x, y, z)


def make_box(dx: float, dy: float, dz: float,
             origin: App.Vector,
             label: str = "Box") -> Part.Shape:
    """
    Создать параллелепипед.

    Parameters
    ----------
    dx, dy, dz : float  — размеры в мм
    origin     : Vector — нижний левый передний угол
    label      : str    — имя объекта
    """
    box = Part.makeBox(dx, dy, dz, origin)
    return box


def make_cylinder(radius: float, height: float,
                  origin: App.Vector,
                  label: str = "Cylinder") -> Part.Shape:
    """Создать цилиндр с осью вдоль Z."""
    cyl = Part.makeCylinder(radius, height, origin,
                            App.Vector(0, 0, 1))
    return cyl


def make_tube(outer_r: float, inner_r: float,
              height: float, origin: App.Vector) -> Part.Shape:
    """Создать трубу (полый цилиндр) с осью вдоль Z."""
    outer = Part.makeCylinder(outer_r, height, origin,
                               App.Vector(0, 0, 1))
    inner = Part.makeCylinder(inner_r, height, origin,
                               App.Vector(0, 0, 1))
    return outer.cut(inner)


def make_square_tube(side: float, thickness: float,
                     height: float,
                     origin: App.Vector) -> Part.Shape:
    """
    Создать квадратную профильную трубу.

    Parameters
    ----------
    side      : float  — внешний размер стороны, мм
    thickness : float  — толщина стенки, мм
    height    : float  — длина трубы (вдоль Z), мм
    origin    : Vector — нижний угол
    """
    outer = Part.makeBox(side, side, height, origin)
    inner_offset = thickness
    inner_origin = vec(origin.x + inner_offset,
                       origin.y + inner_offset,
                       origin.z)
    inner_side = side - 2 * thickness
    inner = Part.makeBox(inner_side, inner_side,
                         height, inner_origin)
    return outer.cut(inner)


def make_rect_tube(width: float, height_sect: float,
                   thickness: float, length: float,
                   origin: App.Vector,
                   axis: str = "Z") -> Part.Shape:
    """
    Прямоугольная профильная труба произвольной ориентации.

    Parameters
    ----------
    width       : float — ширина сечения, мм
    height_sect : float — высота сечения, мм
    thickness   : float — толщина стенки, мм
    length      : float — длина элемента, мм
    origin      : Vector
    axis        : str   — "X", "Y" или "Z"
    """
    if axis == "Z":
        outer = Part.makeBox(width, height_sect, length, origin)
        inner = Part.makeBox(
            width  - 2*thickness,
            height_sect - 2*thickness,
            length,
            vec(origin.x + thickness,
                origin.y + thickness,
                origin.z))
    elif axis == "X":
        outer = Part.makeBox(length, width, height_sect, origin)
        inner = Part.makeBox(
            length,
            width  - 2*thickness,
            height_sect - 2*thickness,
            vec(origin.x,
                origin.y + thickness,
                origin.z + thickness))
    elif axis == "Y":
        outer = Part.makeBox(width, length, height_sect, origin)
        inner = Part.makeBox(
            width  - 2*thickness,
            length,
            height_sect - 2*thickness,
            vec(origin.x + thickness,
                origin.y,
                origin.z + thickness))
    else:
        raise ValueError(f"Неизвестная ось: {axis}")

    return outer.cut(inner)


def make_inclined_beam(pt1: App.Vector,
                       pt2: App.Vector,
                       width: float,
                       height_sect: float,
                       thickness: float) -> Part.Shape:
    """
    Балка/прогон между двумя точками произвольной ориентации.
    Сечение — прямоугольная труба width × height_sect × thickness.
    """
    direction = pt2 - pt1
    length = direction.Length

    if length < 1e-6:
        raise ValueError("Нулевая длина балки")

    # Создаём профиль в плоскости XY
    profile = Part.makeBox(width, height_sect, length,
                           vec(-width/2, -height_sect/2, 0))
    inner = Part.makeBox(
        width  - 2*thickness,
        height_sect - 2*thickness,
        length,
        vec(-width/2 + thickness,
            -height_sect/2 + thickness,
            0))
    tube = profile.cut(inner)

    # Матрица поворота: Z → direction
    z_axis = App.Vector(0, 0, 1)
    norm_dir = App.Vector(direction.x / length,
                          direction.y / length,
                          direction.z / length)

    placement = App.Placement()
    placement.Base = pt1
    rotation = App.Rotation(z_axis, norm_dir)
    placement.Rotation = rotation

    tube = tube.transformShape(placement.toMatrix())
    return tube


def add_shape_to_doc(doc: App.Document,
                     shape: Part.Shape,
                     label: str,
                     color: tuple = (0.7, 0.7, 0.7)) -> None:
    """Добавить форму в документ FreeCAD с цветом."""
    obj = doc.addObject("Part::Feature", label)
    obj.Shape = shape
    if hasattr(obj, "ViewObject") and obj.ViewObject:
        obj.ViewObject.ShapeColor = color


def roof_z(y_mm: float) -> float:
    """
    Высота верха кровли (низа стропильной конструкции)
    в точке y (мм от южной стороны).
    """
    return HEIGHT_SOUTH - (ROOF_SLOPE_RISE / ROOF_SLOPE_RUN) * y_mm


def column_height(y_mm: float) -> float:
    """Высота стойки в точке y (мм от южной стороны)."""
    return roof_z(y_mm)
