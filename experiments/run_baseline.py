"""
Ejecuta la simulación base y compara con teoría de colas M/M/c.
Genera histogramas y tabla comparativa.
"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from src.simulacion.modelo import simular
from src.simulacion.metricas import resumen_simulacion, imprimir_resumen
from src.simulacion.teoria_colas import metricas_mmc
from src.simulacion.config import PLATOS, TASA_LLEGADA


def estimar_tasas_por_plato():
    """
    Estima la tasa de llegada efectiva por plato (λ_plato) y
    la tasa de servicio (μ_plato) a partir de la configuración.
    """
    # λ_plato = tasa de llegada total × probabilidad de pedir ese plato
    lam_por_plato = {}
    mu_por_plato = {}

    for plato, info in PLATOS.items():
        lam_por_plato[plato] = TASA_LLEGADA * info["probabilidad"]
        # μ = 1 / tiempo_medio (clientes por minuto)
        mu_por_plato[plato] = 1.0 / info["tiempo_medio"]

    return lam_por_plato, mu_por_plato


def comparar_mmc(resultados):
    """
    Compara los resultados de la simulación con las predicciones M/M/c.
    """
    lam_por_plato, mu_por_plato = estimar_tasas_por_plato()
    c_por_plato = {p: info["ventanillas"] for p, info in PLATOS.items()}

    print("\n" + "=" * 80)
    print("COMPARACIÓN CON TEORÍA DE COLAS M/M/c")
    print("=" * 80)

    filas = []
    for plato in PLATOS:
        lam = lam_por_plato[plato]
        mu = mu_por_plato[plato]
        c = c_por_plato[plato]

        m = metricas_mmc(lam, mu, c)

        # Espera media observada en la simulación
        esperas = resultados["esperas_por_plato"][plato]
        media_sim = np.mean(esperas) if esperas else 0.0

        filas.append({
            "Plato": plato.capitalize(),
            "λ (1/min)": f"{lam:.4f}",
            "μ (1/min)": f"{mu:.4f}",
            "c": c,
            "ρ": f"{m['rho']:.3f}" if m['rho'] != float('inf') else "∞",
            "Wq_teórico (min)": f"{m['Wq']:.2f}" if m['Wq'] != float('inf') else "∞",
            "Wq_simulado (min)": f"{media_sim:.2f}",
            "n_sim": len(esperas),
        })

    df = pd.DataFrame(filas)
    print(df.to_string(index=False))

    # Aviso si el sistema está saturado según M/M/c
    print("\n--- Diagnóstico ---")
    for plato in PLATOS:
        lam = lam_por_plato[plato]
        mu = mu_por_plato[plato]
        c = c_por_plato[plato]
        m = metricas_mmc(lam, mu, c)

        if m['rho'] >= 1:
            print(f"  ⚠️  {plato.upper():12s}: SATURADO (ρ={m['rho']:.2f} ≥ 1) → cola infinita")
        elif m['rho'] > 0.85:
            print(f"  ⚠️  {plato.upper():12s}: Cerca de saturación (ρ={m['rho']:.2f})")
        else:
            print(f"  ✅ {plato.upper():12s}: Estable (ρ={m['rho']:.2f})")

    # Guardar CSV
    df.to_csv("experiments/results/comparacion_mmc.csv", index=False)
    print("\n✅ Comparación guardada en experiments/results/comparacion_mmc.csv")

    return df


def main():
    os.makedirs("experiments/results", exist_ok=True)

    print("Ejecutando simulación base (480 min, 10 réplicas)...")
    print("=" * 80)

    # Ejecutar 10 réplicas para tener más datos
    todas_esperas = {p: [] for p in PLATOS}
    todos_tiempos = []

    for semilla in range(10):
        r = simular(tiempo_simulacion=480, semilla=semilla)
        for plato, esperas in r["esperas_por_plato"].items():
            todas_esperas[plato].extend(esperas)
        todos_tiempos.extend(r["tiempos_totales"])

    resultados = {
        "esperas_por_plato": todas_esperas,
        "tiempos_totales": todos_tiempos,
    }

    resumen = resumen_simulacion(resultados)
    imprimir_resumen(resumen)

    # Comparación con teoría de colas
    comparar_mmc(resultados)

    # ===== Histogramas =====
    print("\n📈 Generando histogramas...")

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    axes = axes.flatten()

    for i, plato in enumerate(PLATOS):
        esperas = todas_esperas[plato]
        if esperas:
            axes[i].hist(esperas, bins=30, color="#5B9BD5", edgecolor="black", alpha=0.8)
            axes[i].axvline(np.mean(esperas), color="red", linestyle="--",
                            label=f"Media: {np.mean(esperas):.2f} min")
            axes[i].set_title(f"Espera: {plato.capitalize()}")
            axes[i].set_xlabel("Tiempo (min)")
            axes[i].set_ylabel("Frecuencia")
            axes[i].legend(fontsize=9)
            axes[i].grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig("experiments/results/histogramas_por_plato.png", dpi=100)
    plt.close()
    print("  ✅ experiments/results/histogramas_por_plato.png")

    # Histograma tiempo total
    plt.figure(figsize=(8, 4))
    plt.hist(todos_tiempos, bins=30, color="#8BC34A", edgecolor="black", alpha=0.8)
    plt.axvline(np.mean(todos_tiempos), color="red", linestyle="--",
                label=f"Media: {np.mean(todos_tiempos):.2f} min")
    plt.title("Tiempo total en el restaurante")
    plt.xlabel("Tiempo (min)")
    plt.ylabel("Frecuencia")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("experiments/results/histograma_tiempo_total.png", dpi=100)
    plt.close()
    print("  ✅ experiments/results/histograma_tiempo_total.png")

    print("\n✅ Resultados guardados en experiments/results/")


if __name__ == "__main__":
    main()