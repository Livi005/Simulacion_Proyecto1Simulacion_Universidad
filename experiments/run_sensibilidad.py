"""
Análisis de sensibilidad: cómo varían las métricas al cambiar la tasa de llegada.
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
from src.simulacion.modelo import simular
from src.simulacion.metricas import resumen_simulacion


def main():
    os.makedirs("experiments/results", exist_ok=True)
    print("Análisis de sensibilidad: variando tasa de llegada...")

    resultados = []
    for tasa in [0.2, 0.25, 0.33, 0.4, 0.5]:  # clientes/min
        from src.simulacion import config
        config.TASA_LLEGADA = tasa
        r = simular(tiempo_simulacion=240, semilla=42)
        resumen = resumen_simulacion(r)
        resultados.append({
            "tasa_llegada": tasa,
            "tiempo_total_medio": resumen["tiempo_total"]["media"],
            "espera_pollo": resumen["esperas_por_plato"]["pollo"]["media"],
            "espera_empanadas": resumen["esperas_por_plato"]["empanadas"]["media"],
        })

    df = pd.DataFrame(resultados)
    df.to_csv("experiments/results/sensibilidad.csv", index=False)

    plt.figure(figsize=(8, 5))
    plt.plot(df["tasa_llegada"], df["tiempo_total_medio"], marker="o", color="#2C5F8D")
    plt.title("Tiempo total medio vs tasa de llegada")
    plt.xlabel("Tasa de llegada (clientes/min)")
    plt.ylabel("Tiempo total medio (min)")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("experiments/results/sensibilidad.png")
    plt.close()

    print("✅ Resultados guardados en experiments/results/")


if __name__ == "__main__":
    main()