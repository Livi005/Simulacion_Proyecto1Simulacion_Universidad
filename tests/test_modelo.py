import random
from src.simulacion.modelo import simular, elegir_menu


def test_elegir_menu_devuelve_lista():
    random.seed(1)
    menu = elegir_menu()
    assert isinstance(menu, list)
    assert len(menu) > 0


def test_simulacion_basica():
    r = simular(tiempo_simulacion=60, semilla=42)
    assert "esperas_por_plato" in r
    assert "tiempos_totales" in r
    assert len(r["tiempos_totales"]) > 0