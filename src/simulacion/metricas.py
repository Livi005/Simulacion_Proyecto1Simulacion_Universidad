"""
Cálculo de métricas y estadísticas a partir de los resultados de simulación.
"""
import numpy as np
from scipy import stats


def intervalo_confianza(data, confianza=0.95):
    """Devuelve (media, límite_inferior, límite_superior)."""
    if len(data) == 0:
        return 0.0, 0.0, 0.0
    n = len(data)
    media = float(np.mean(data))
    if n < 2:
        return media, media, media
    sem = stats.sem(data)
    h = sem * stats.t.ppf((1 + confianza) / 2.0, n - 1)
    # Clamp: los tiempos de espera no pueden ser negativos
    li = max(0.0, media - h)
    ls = media + h
    return media, li, ls


def resumen_simulacion(resultados):
    """
    Devuelve un dict con estadísticas clave de la simulación.
    """
    resumen = {
        "esperas_por_plato": {},
        "tiempo_total": {},
        "n_clientes": len(resultados["tiempos_totales"]),
    }

    for plato, esperas in resultados["esperas_por_plato"].items():
        media, li, ls = intervalo_confianza(esperas)
        resumen["esperas_por_plato"][plato] = {
            "n": len(esperas),
            "media": media,
            "ic_lower": li,
            "ic_upper": ls,
        }

    media, li, ls = intervalo_confianza(resultados["tiempos_totales"])
    resumen["tiempo_total"] = {
        "n": len(resultados["tiempos_totales"]),
        "media": media,
        "ic_lower": li,
        "ic_upper": ls,
    }

    return resumen


def imprimir_resumen(resumen):
    """Imprime el resumen de forma legible."""
    print("\n--- Estadísticas por plato ---")
    for plato, info in resumen["esperas_por_plato"].items():
        if info["n"] > 0:
            print(f"{plato.capitalize():12s}: "
                  f"n={info['n']:4d}, "
                  f"media={info['media']:.2f} min, "
                  f"IC95%=[{info['ic_lower']:.2f}, {info['ic_upper']:.2f}]")
        else:
            print(f"{plato.capitalize():12s}: sin datos")

    info = resumen["tiempo_total"]
    print(f"\nTiempo total:  n={info['n']:4d}, "
          f"media={info['media']:.2f} min, "
          f"IC95%=[{info['ic_lower']:.2f}, {info['ic_upper']:.2f}]")

def intervalo_confianza(data, confianza=0.95):
    """Devuelve (media, límite_inferior, límite_superior)."""
    if len(data) == 0:
        return 0.0, 0.0, 0.0
    n = len(data)
    media = float(np.mean(data))
    if n < 2:
        return media, media, media
    sem = stats.sem(data)
    h = sem * stats.t.ppf((1 + confianza) / 2.0, n - 1)
    # Clamp: los tiempos de espera no pueden ser negativos
    li = max(0.0, media - h)
    ls = media + h
    return media, li, ls