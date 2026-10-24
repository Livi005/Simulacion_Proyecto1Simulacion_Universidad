"""
Optimización de la asignación de ventanillas por plato.
Usa Optuna para minimizar el tiempo medio de espera total.

Correcciones aplicadas:
- Cada trial usa una semilla distinta → hay variabilidad real.
- Se promedian varias réplicas por trial → resultados más robustos.
- Se penaliza la saturación (si ρ >= 1 para algún plato, se descarta).
- Se mide el tiempo total de optimización.
- Se generan gráficos comparativos baseline vs optimizado.
"""
import os
import time
import optuna
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from src.simulacion.modelo import simular
from src.simulacion.metricas import resumen_simulacion


REPLICAS_POR_TRIAL = 3
TIEMPO_SIMULACION_TRIAL = 240
PENALIZACION_SATURACION = 1000.0


def objective(trial):
    """Función objetivo para Optuna. Minimiza tiempo total + esperas críticas."""
    platos_config = {
        "rollitos":  {"probabilidad": 0.2, "tiempo_medio": 4.0,
                      "ventanillas": trial.suggest_int("rollitos", 1, 3)},
        "pollo":     {"probabilidad": 0.3, "tiempo_medio": 5.0,
                      "ventanillas": trial.suggest_int("pollo", 1, 4)},
        "arroz":     {"probabilidad": 0.3, "tiempo_medio": 3.0,
                      "ventanillas": trial.suggest_int("arroz", 1, 4)},
        "empanadas": {"probabilidad": 0.2, "tiempo_medio": 6.0,
                      "ventanillas": trial.suggest_int("empanadas", 1, 3)},
    }

    total_ventanillas = sum(p["ventanillas"] for p in platos_config.values())
    if total_ventanillas > 10:
        return PENALIZACION_SATURACION

    tiempos_medios = []
    tiempos_empanadas = []
    tiempos_pollo = []

    for replica in range(REPLICAS_POR_TRIAL):
        semilla = trial.number * 100 + replica
        r = simular(
            tiempo_simulacion=TIEMPO_SIMULACION_TRIAL,
            platos_config=platos_config,
            semilla=semilla,
        )
        resumen = resumen_simulacion(r)

        for plato, info in resumen["esperas_por_plato"].items():
            if info["n"] > 0 and info["media"] > 50:
                return PENALIZACION_SATURACION

        tiempos_medios.append(resumen["tiempo_total"]["media"])
        tiempos_empanadas.append(resumen["esperas_por_plato"]["empanadas"]["media"])
        tiempos_pollo.append(resumen["esperas_por_plato"]["pollo"]["media"])

    valor = (
        0.5 * np.mean(tiempos_medios)
        + 0.25 * np.mean(tiempos_empanadas)
        + 0.25 * np.mean(tiempos_pollo)
    )
    return valor


def evaluar_configuracion(platos_config, n_replicas=10, tiempo=480):
    """
    Evalúa una configuración con N réplicas y devuelve métricas agregadas.
    """
    todas_esperas = {plato: [] for plato in platos_config}
    todos_tiempos = []

    for semilla in range(n_replicas):
        r = simular(tiempo_simulacion=tiempo, platos_config=platos_config, semilla=semilla)
        for plato, esperas in r["esperas_por_plato"].items():
            todas_esperas[plato].extend(esperas)
        todos_tiempos.extend(r["tiempos_totales"])

    metricas = {
        "esperas_por_plato": {
            plato: {
                "n": len(esperas),
                "media": float(np.mean(esperas)) if esperas else 0.0,
            }
            for plato, esperas in todas_esperas.items()
        },
        "tiempo_total": {
            "n": len(todos_tiempos),
            "media": float(np.mean(todos_tiempos)) if todos_tiempos else 0.0,
        },
    }
    return metricas


def main():
    os.makedirs("experiments/results", exist_ok=True)
    optuna.logging.set_verbosity(optuna.logging.WARNING)

    print("=" * 70)
    print("Optimización de asignación de ventanillas (Optuna, 50 trials)")
    print("=" * 70)
    print(f"Réplicas por trial: {REPLICAS_POR_TRIAL}")
    print(f"Tiempo por simulación: {TIEMPO_SIMULACION_TRIAL} min")
    print(f"Presupuesto máximo: 10 ventanillas")
    print("=" * 70)

    # ===== Baseline (config original saturada) =====
    print("\n📊 Evaluando baseline (configuración original)...")
    baseline_config = {
        "rollitos":  {"probabilidad": 0.2, "tiempo_medio": 4.0, "ventanillas": 1},
        "pollo":     {"probabilidad": 0.3, "tiempo_medio": 5.0, "ventanillas": 2},
        "arroz":     {"probabilidad": 0.3, "tiempo_medio": 3.0, "ventanillas": 1},
        "empanadas": {"probabilidad": 0.2, "tiempo_medio": 6.0, "ventanillas": 1},
    }
    metricas_baseline = evaluar_configuracion(baseline_config, n_replicas=10)
    print(f"  Tiempo total medio: {metricas_baseline['tiempo_total']['media']:.2f} min")
    for plato, info in metricas_baseline["esperas_por_plato"].items():
        print(f"    {plato:12s}: {info['media']:.2f} min (n={info['n']})")

    # ===== Optimización =====
    print("\n🔍 Iniciando optimización...")
    start = time.time()

    study = optuna.create_study(
        direction="minimize",
        study_name="restaurante_optimizacion",
    )
    study.optimize(objective, n_trials=50, show_progress_bar=True)

    elapsed = time.time() - start
    print(f"\n⏱️  Tiempo total de optimización: {elapsed:.2f} segundos")
    print(f"   Tiempo medio por trial: {elapsed/50*1000:.1f} ms")

    print(f"\n✅ Mejor valor objetivo: {study.best_value:.2f}")
    print(f"\n📊 Mejor configuración de ventanillas:")
    total = 0
    for k, v in study.best_params.items():
        print(f"   {k:12s}: {v} ventanilla(s)")
        total += v
    print(f"   {'TOTAL':12s}: {total} ventanillas")

    # ===== Evaluación detallada del optimizado =====
    print("\n" + "=" * 70)
    print("Evaluación detallada de la mejor configuración (10 réplicas × 480 min)")
    print("=" * 70)

    mejor_config = {
        "rollitos":  {"probabilidad": 0.2, "tiempo_medio": 4.0,
                      "ventanillas": study.best_params["rollitos"]},
        "pollo":     {"probabilidad": 0.3, "tiempo_medio": 5.0,
                      "ventanillas": study.best_params["pollo"]},
        "arroz":     {"probabilidad": 0.3, "tiempo_medio": 3.0,
                      "ventanillas": study.best_params["arroz"]},
        "empanadas": {"probabilidad": 0.2, "tiempo_medio": 6.0,
                      "ventanillas": study.best_params["empanadas"]},
    }
    metricas_opt = evaluar_configuracion(mejor_config, n_replicas=10)

    print(f"\nTiempo total medio: {metricas_opt['tiempo_total']['media']:.2f} min "
          f"(n={metricas_opt['tiempo_total']['n']})")
    for plato, info in metricas_opt["esperas_por_plato"].items():
        print(f"  {plato.capitalize():12s}: {info['media']:.2f} min (n={info['n']})")

    # ===== Comparación =====
    print("\n" + "=" * 70)
    print("COMPARACIÓN BASELINE vs OPTIMIZADO")
    print("=" * 70)
    print(f"{'Métrica':<18} {'Baseline':>12} {'Optimizado':>12} {'Mejora':>10}")
    print("-" * 70)

    for plato in ["rollitos", "pollo", "arroz", "empanadas"]:
        b = metricas_baseline["esperas_por_plato"][plato]["media"]
        o = metricas_opt["esperas_por_plato"][plato]["media"]
        mejora = (b - o) / b * 100 if b > 0 else 0
        print(f"{plato.capitalize():<18} {b:>10.2f} min {o:>10.2f} min {mejora:>8.1f}%")

    b_total = metricas_baseline["tiempo_total"]["media"]
    o_total = metricas_opt["tiempo_total"]["media"]
    mejora_total = (b_total - o_total) / b_total * 100
    print("-" * 70)
    print(f"{'TOTAL':<18} {b_total:>10.2f} min {o_total:>10.2f} min {mejora_total:>8.1f}%")

    # ===== Gráficos =====
    print("\n📈 Generando gráficos...")

    platos = ["rollitos", "pollo", "arroz", "empanadas"]
    b_vals = [metricas_baseline["esperas_por_plato"][p]["media"] for p in platos]
    o_vals = [metricas_opt["esperas_por_plato"][p]["media"] for p in platos]

    x = np.arange(len(platos))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 5))
    bars1 = ax.bar(x - width/2, b_vals, width, label="Baseline", color="#D4744A")
    bars2 = ax.bar(x + width/2, o_vals, width, label="Optimizado", color="#2C5F8D")
    ax.set_xlabel("Plato")
    ax.set_ylabel("Espera media (min)")
    ax.set_title("Comparación de tiempos de espera: Baseline vs Optimizado")
    ax.set_xticks(x)
    ax.set_xticklabels([p.capitalize() for p in platos])
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    # Añadir etiquetas con los valores
    for bar in bars1:
        h = bar.get_height()
        ax.annotate(f"{h:.1f}", xy=(bar.get_x() + bar.get_width()/2, h),
                    xytext=(0, 3), textcoords="offset points",
                    ha="center", fontsize=9)
    for bar in bars2:
        h = bar.get_height()
        ax.annotate(f"{h:.1f}", xy=(bar.get_x() + bar.get_width()/2, h),
                    xytext=(0, 3), textcoords="offset points",
                    ha="center", fontsize=9)

    plt.tight_layout()
    plt.savefig("experiments/results/comparacion_baseline_opt.png", dpi=100)
    plt.close()
    print("  ✅ experiments/results/comparacion_baseline_opt.png")

    # Guardar CSV de la optimización
    df = study.trials_dataframe()
    df.to_csv("experiments/results/optimizacion.csv", index=False)

    # Guardar la mejor configuración
    with open("experiments/results/mejor_config.txt", "w", encoding="utf-8") as f:
        f.write(f"Mejor valor objetivo: {study.best_value:.2f}\n")
        f.write(f"Tiempo de optimización: {elapsed:.2f} s\n")
        f.write("Configuración de ventanillas:\n")
        for k, v in study.best_params.items():
            f.write(f"  {k}: {v}\n")
        f.write(f"  TOTAL: {total}\n")
        f.write("\nComparación baseline vs optimizado:\n")
        for plato in platos:
            b = metricas_baseline["esperas_por_plato"][plato]["media"]
            o = metricas_opt["esperas_por_plato"][plato]["media"]
            mejora = (b - o) / b * 100 if b > 0 else 0
            f.write(f"  {plato}: {b:.2f} -> {o:.2f} min ({mejora:.1f}% mejora)\n")
        f.write(f"  TOTAL: {b_total:.2f} -> {o_total:.2f} min ({mejora_total:.1f}% mejora)\n")

    print("\n✅ Resultados guardados en experiments/results/")
    

if __name__ == "__main__":
    import time
    from src.simulacion.modelo import simular
    
    # Test de rendimiento
    print("\n🧪 Test de rendimiento de SimPy:")
    inicio = time.time()
    for i in range(10):
        simular(tiempo_simulacion=240, semilla=i)
    total = time.time() - inicio
    print(f"   10 simulaciones de 240 min: {total:.3f}s")
    print(f"   Tiempo medio por simulación: {total/10*1000:.1f} ms")
    
    main()
