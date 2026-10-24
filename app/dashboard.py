"""
Dashboard interactivo con Streamlit para el restaurante chino.
Ejecutar con: streamlit run app/dashboard.py
"""
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sys
sys.path.append(".")

from src.simulacion.modelo import simular
from src.simulacion.metricas import resumen_simulacion
from src.simulacion.config import PLATOS


# ---------- Configuración de la página ----------
st.set_page_config(
    page_title="Simulación Restaurante Chino",
    page_icon="🥡",
    layout="wide",
)

st.title("🥡 Simulación de Restaurante Chino")
st.markdown(
    "Ajusta los parámetros, ejecuta la simulación y compara configuraciones "
    "en tiempo real. Basado en SimPy + Optuna + teoría de colas M/M/c."
)

# ---------- Sidebar: parámetros ----------
st.sidebar.header("⚙️ Parámetros de simulación")

tiempo_sim = st.sidebar.slider("Duración (min)", 60, 600, 240, 30)
tasa_llegada_hora = st.sidebar.slider("Tasa de llegada (clientes/h)", 10, 60, 40, 5)

st.sidebar.subheader("Ventanillas por plato")
v_rollitos = st.sidebar.slider("Rollitos", 1, 4, 1)
v_pollo = st.sidebar.slider("Pollo", 1, 4, 2)
v_arroz = st.sidebar.slider("Arroz", 1, 4, 1)
v_empanadas = st.sidebar.slider("Empanadas", 1, 4, 1)

# Actualizar configuración global
from src.simulacion import config
config.TASA_LLEGADA = tasa_llegada_hora / 60

platos_config = {
    "rollitos":  {"probabilidad": 0.2, "tiempo_medio": 4.0, "ventanillas": v_rollitos},
    "pollo":     {"probabilidad": 0.3, "tiempo_medio": 5.0, "ventanillas": v_pollo},
    "arroz":     {"probabilidad": 0.3, "tiempo_medio": 3.0, "ventanillas": v_arroz},
    "empanadas": {"probabilidad": 0.2, "tiempo_medio": 6.0, "ventanillas": v_empanadas},
}

total_ventanillas = sum(p["ventanillas"] for p in platos_config.values())
st.sidebar.metric("Total ventanillas", total_ventanillas)

# ---------- Función auxiliar ----------
def evaluar(config_platos, n_replicas=5, tiempo=240):
    """Ejecuta varias réplicas y agrega resultados."""
    todas_esperas = {p: [] for p in config_platos}
    todos_tiempos = []
    for semilla in range(n_replicas):
        r = simular(tiempo_simulacion=tiempo, platos_config=config_platos, semilla=semilla)
        for plato, esperas in r["esperas_por_plato"].items():
            todas_esperas[plato].extend(esperas)
        todos_tiempos.extend(r["tiempos_totales"])
    return todas_esperas, todos_tiempos


# ---------- Botón de ejecución ----------
if st.button("▶️ Ejecutar simulación", type="primary"):
    with st.spinner("Simulando..."):
        # Configuración actual (personalizada por el usuario)
        esperas_actual, tiempos_actual = evaluar(
            platos_config, n_replicas=5, tiempo=tiempo_sim
        )

        # Baseline (configuración original saturada)
        baseline_config = {
            "rollitos":  {"probabilidad": 0.2, "tiempo_medio": 4.0, "ventanillas": 1},
            "pollo":     {"probabilidad": 0.3, "tiempo_medio": 5.0, "ventanillas": 2},
            "arroz":     {"probabilidad": 0.3, "tiempo_medio": 3.0, "ventanillas": 1},
            "empanadas": {"probabilidad": 0.2, "tiempo_medio": 6.0, "ventanillas": 1},
        }
        esperas_baseline, tiempos_baseline = evaluar(
            baseline_config, n_replicas=5, tiempo=tiempo_sim
        )

    # ---------- Métricas clave ----------
    st.subheader("📊 Resumen")

    media_actual = np.mean(tiempos_actual) if tiempos_actual else 0
    media_baseline = np.mean(tiempos_baseline) if tiempos_baseline else 0
    mejora = (media_baseline - media_actual) / media_baseline * 100 if media_baseline > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Clientes atendidos", len(tiempos_actual))
    col2.metric("Tiempo actual", f"{media_actual:.2f} min")
    col3.metric("Baseline", f"{media_baseline:.2f} min")
    col4.metric("Mejora", f"{mejora:.1f}%", delta=f"{mejora:.1f}%")

    # ---------- Tabla comparativa por plato ----------
    st.subheader("🍜 Tiempos de espera por plato")

    filas = []
    for plato in platos_config:
        b = np.mean(esperas_baseline[plato]) if esperas_baseline[plato] else 0
        a = np.mean(esperas_actual[plato]) if esperas_actual[plato] else 0
        m = (b - a) / b * 100 if b > 0 else 0
        filas.append({
            "Plato": plato.capitalize(),
            "Ventanillas": platos_config[plato]["ventanillas"],
            "Baseline (min)": round(b, 2),
            "Actual (min)": round(a, 2),
            "Mejora (%)": round(m, 1),
        })
    df = pd.DataFrame(filas)
    st.dataframe(df, width="stretch")

    # ---------- Gráfico de barras comparativo ----------
    st.subheader("📈 Comparación visual")

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Barras por plato
    platos = list(platos_config.keys())
    b_vals = [np.mean(esperas_baseline[p]) if esperas_baseline[p] else 0 for p in platos]
    a_vals = [np.mean(esperas_actual[p]) if esperas_actual[p] else 0 for p in platos]

    x = np.arange(len(platos))
    width = 0.35
    axes[0].bar(x - width/2, b_vals, width, label="Baseline", color="#D4744A")
    axes[0].bar(x + width/2, a_vals, width, label="Actual", color="#2C5F8D")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels([p.capitalize() for p in platos])
    axes[0].set_ylabel("Espera media (min)")
    axes[0].set_title("Espera por plato")
    axes[0].legend()
    axes[0].grid(axis="y", alpha=0.3)

    # Histograma tiempo total
    axes[1].hist(tiempos_baseline, bins=30, alpha=0.6, color="#D4744A",
                 label=f"Baseline (μ={media_baseline:.1f})", edgecolor="black")
    axes[1].hist(tiempos_actual, bins=30, alpha=0.6, color="#2C5F8D",
                 label=f"Actual (μ={media_actual:.1f})", edgecolor="black")
    axes[1].set_xlabel("Tiempo total (min)")
    axes[1].set_ylabel("Frecuencia")
    axes[1].set_title("Distribución del tiempo total")
    axes[1].legend()
    axes[1].grid(alpha=0.3)

    plt.tight_layout()
    st.pyplot(fig)

    # ---------- Descargar CSV ----------
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "📥 Descargar resultados (CSV)",
        data=csv,
        file_name="resultados_simulacion.csv",
        mime="text/csv",
    )

else:
    st.info("👈 Ajusta los parámetros en la barra lateral y pulsa **Ejecutar simulación**.")

    # Mostrar configuración actual
    st.subheader("Configuración actual")
    cfg_df = pd.DataFrame([
        {
            "Plato": p.capitalize(),
            "Probabilidad": cfg["probabilidad"],
            "Tiempo medio (min)": cfg["tiempo_medio"],
            "Ventanillas": cfg["ventanillas"],
        }
        for p, cfg in platos_config.items()
    ])
    st.dataframe(cfg_df, width="stretch")

# ---------- Footer ----------
st.markdown("---")
st.caption(
    "Simulación de eventos discretos · SimPy + Optuna + Streamlit · "
    "Proyecto de portafolio"
)