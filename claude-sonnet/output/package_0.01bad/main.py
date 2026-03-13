# main.py
# ============================================================
# Главный скрипт — запуск из FreeCAD Python Console:
#   exec(open('/path/to/main.py').read())
# ============================================================

import FreeCAD as App
import FreeCADGui as Gui
import time

# Импорт модулей проекта
from constants        import *
from piles            import build_piles
from columns          import build_columns
from beams            import build_beams, build_purlins
from trusses          import build_trusses
from roofing          import build_roofing
from walls_dpk        import build_dpk_walls
from utility_block    import build_utility_block
from pavement         import build_pavement
from annotations      import build_annotations


def create_document(name: str = "Canopy_Kingisepp") -> App.Document:
    """Создать или получить документ FreeCAD."""
    if name in [d.Name for d in App.listDocuments().values()]:
        doc = App.getDocument(name)
        # Очистить существующие объекты
        for obj in doc.Objects:
            doc.removeObject(obj.Name)
        print(f"[main] Документ '{name}' очищен")
    else:
        doc = App.newDocument(name)
        print(f"[main] Создан документ '{name}'")
    return doc


def set_view(doc: App.Document) -> None:
    """Настроить вид после построения."""
    try:
        Gui.activeDocument().activeView().viewIsometric()
        Gui.SendMsgToActiveView("ViewFit")
        Gui.activeDocument().activeView().setCameraType("Perspective")
    except Exception as e:
        print(f"[main] Настройка вида: {e}")


def print_summary() -> None:
    """Вывести итоговую сводку проекта."""
    print("\n" + "="*60)
    print("  ИТОГОВАЯ СВОДКА — НАВЕС 12×7 М, КИНГИСЕПП")
    print("="*60)
    print(f"  Площадь навеса:      {CANOPY_LENGTH/1000:.0f} × "
          f"{CANOPY_WIDTH/1000:.0f} = "
          f"{CANOPY_LENGTH*CANOPY_WIDTH/1e6:.0f} м²")
    print(f"  Площадь кровли:      "
          f"{(CANOPY_LENGTH+2*ROOF_OVERHANG)*(CANOPY_WIDTH+2*ROOF_OVERHANG)/1e6:.1f} м²")
    print(f"  Уклон кровли:        {ROOF_ANGLE_DEG:.1f}°")
    print(f"  Высота (юг/север):   "
          f"{HEIGHT_SOUTH/1000:.2f} / {HEIGHT_NORTH/1000:.2f} м")
    print(f"  Снеговой район:      {SNOW_REGION} "
          f"(S₀ = {SNOW_S0_KPA} кПа)")
    print(f"  Ветровой район:      {WIND_REGION} "
          f"(w₀ = {WIND_W0_KPA} кПа)")
    print(f"  Глубина промерзания: {FROST_DEPTH_M} м")
    print(f"  Расчётная нагрузка:  {DESIGN_LOAD_KG_M2} кг/м²")
    print(f"  Стоек:               {9}")
    print(f"  Свай:                {11}")
    print(f"  Хозблок:             "
          f"{UB_LENGTH/1000:.0f} × {UB_WIDTH/1000:.0f} м")
    print("="*60 + "\n")


def main() -> None:
    """Основная функция построения модели."""

    t_start = time.time()
    print("\n" + "="*60)
    print("  ПОСТРОЕНИЕ МОДЕЛИ НАВЕСА — КИНГИСЕПП")
    print("="*60)

    # 1. Создать документ
    doc = create_document()

    # 2. Фундамент
    print("\n[main] → Сваи...")
    build_piles(doc)

    # 3. Несущий каркас
    print("\n[main] → Стойки...")
    build_columns(doc)

    print("\n[main] → Балки...")
    build_beams(doc)

    print("\n[main] → Фермы...")
    build_trusses(doc)

    print("\n[main] → Прогоны...")
    build_purlins(doc)

    # 4. Кровля
    print("\n[main] → Металлочерепица...")
    build_roofing(doc)

    # 5. Ограждения и стены
    print("\n[main] → Обшивка ДПК...")
    build_dpk_walls(doc)

    # 6. Хозблок
    print("\n[main] → Хозблок...")
    build_utility_block(doc)

    # 7. Благоустройство
    print("\n[main] → Брусчатка...")
    build_pavement(doc)

    # 8. Аннотации
    print("\n[main] → Аннотации...")
    build_annotations(doc)

    # 9. Финализация
    doc.recompute()
    set_view(doc)

    t_end = time.time()
    dt    = t_end - t_start

    print_summary()
    print(f"[main] Построение завершено за {dt:.1f} с")
    print(f"[main] Объектов в документе: {len(doc.Objects)}")


# ============================================================
# Точка входа
# ============================================================
if __name__ == "__main__":
    main()


''''

# В консоли FreeCAD Python:
import sys
sys.path.insert(0, '/home/sergey/study/freecad/хозблок/package_0.01')
exec(open('/home/sergey/study/freecad/хозблок/package_0.01/main.py').read())

'''