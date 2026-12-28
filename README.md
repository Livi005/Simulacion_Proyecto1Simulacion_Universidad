# Simulación de restaurante

A discrete-event simulation of a restaurant that studies waiting times and resource allocation through queueing models and optimization.

![Categoría](https://img.shields.io/badge/categoría-Simulaci%C3%B3n-EA580C?style=flat-square) ![Tecnología](https://img.shields.io/badge/tecnología-Python-EA580C?style=flat-square)

---

# Simulación de Eventos Discretos: Restaurante Chino

Simulación de un restaurante chino con **SimPy**, optimización de recursos con **Optuna**, validación con **teoría de colas M/M/c**, y dashboard interactivo con **Streamlit**.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![SimPy](https://img.shields.io/badge/SimPy-4.1-green)
![Streamlit](https://img.shields.io/badge/Streamlit-1.66-red)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 📌 Descripción

Este proyecto modela el sistema de atención de un restaurante chino con cuatro tipos de platos servidos en ventanillas separadas. Se simulan llegadas Poisson, tiempos de servicio exponenciales y combinaciones probabilísticas de menús. El objetivo es **optimizar la asignación de ventanillas** para minimizar los tiempos de espera bajo un presupuesto de recursos.

### Hallazgos principales

- La configuración original estaba **saturada**: 31.45 min de espera media por cliente.
- La optimización con Optuna encontró una configuración con **10 ventanillas** que reduce el tiempo total a **7.02 min (-77.7%)**.
- El modelo analítico **M/M/c no captura las dependencias entre platos**, con discrepancias de hasta 11.5×.

---

## 🎯 Características

- ✅ Modelo SimPy con llegadas Poisson y servicios exponenciales.
- ✅ Cuatro platos con combinaciones probabilísticas.
- ✅ Intervalos de confianza al 95% y tests estadísticos.
- ✅ Optimización de recursos con **Optuna**.
- ✅ Validación con **teoría de colas M/M/c**.
- ✅ Análisis de sensibilidad ante cambios en la tasa de llegada.
- ✅ Dashboard interactivo con **Streamlit**.
- ✅ Tests unitarios con **pytest**.
- ✅ Código modular y reproducible.

---

## 📦 Instalación

```bash
# Clonar
git clone <repo-url>
cd Proyecto_Simulacion_Restaurante

# Entorno virtual
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux/Mac

# Dependencias
pip install -r requirements.txt
```

---

## 🚀 Uso

### 1. Simulación base (con comparación M/M/c)

```bash
python -m experiments.run_baseline
```

Genera histogramas por plato, comparación con teoría de colas y CSV con resultados.

### 2. Optimización de ventanillas

```bash
python -m experiments.run_optimizacion
```

Ejecuta 50 trials con Optuna, encuentra la mejor configuración y genera gráficos comparativos.

### 3. Análisis de sensibilidad

```bash
python -m experiments.run_sensibilidad
```

Varía la tasa de llegada y muestra cómo cambian los tiempos totales.

### 4. Dashboard interactivo

```bash
streamlit run app/dashboard.py
```

Abre http://localhost:8501 en el navegador. Ajusta parámetros con sliders y ejecuta la simulación en vivo.

### 5. Tests

```bash
pytest tests/ -v
```

---

## 📊 Resultados

### Baseline vs Optimizado

| Plato | Baseline | Optimizado | Mejora |
|---|---:|---:|---:|
| Rollitos | 52.62 min | 3.27 min | **-93.8%** |
| Pollo | 2.48 min | 0.18 min | -92.8% |
| Arroz | 3.90 min | 0.28 min | -92.8% |
| Empanadas | 8.44 min | 0.04 min | -99.5% |
| **TOTAL** | **31.45 min** | **7.02 min** | **-77.7%** |

### Comparación con teoría de colas

| Plato | ρ | Wq_teórico | Wq_simulado | Diferencia |
|---|---:|---:|---:|---:|
| Rollitos | 0.533 | 4.57 | 52.62 | 11.5× |
| Pollo | 0.500 | 1.67 | 2.48 | 1.5× |
| Arroz | 0.600 | 4.50 | 3.90 | 0.87× |
| Empanadas | 0.800 | 24.00 | 8.44 | 0.35× |

**Conclusión:** el modelo M/M/c subestima las esperas cuando hay dependencias entre servicios.

---

## 📁 Estructura del proyecto

```
Proyecto_Simulacion_Restaurante/
│
├── README.md
├── requirements.txt
├── setup.py
├── pyproject.toml
├── .gitignore
│
├── src/
│   └── simulacion/
│       ├── __init__.py
│       ├── config.py            # Parámetros globales
│       ├── modelo.py            # Simulación SimPy
│       ├── metricas.py          # ICs y estadísticas
│       ├── optimizacion.py      # Optuna
│       └── teoria_colas.py      # Fórmulas M/M/c
│
├── app/
│   └── dashboard.py             # Streamlit
│
├── experiments/
│   ├── run_baseline.py
│   ├── run_optimizacion.py
│   ├── run_sensibilidad.py
│   └── results/                 # CSVs y PNGs generados
│
├── tests/
│   ├── test_modelo.py
│   ├── test_metricas.py
│   └── test_teoria_colas.py
│
├── docs/
│   ├── memoria.md
│   ├── memoria.pdf
│   └── figs/
│
└── notebooks/
    └── exploratory.ipynb
```

---

## 🛠️ Tecnologías

| Tecnología | Uso |
|---|---|
| **SimPy** | Simulación de eventos discretos |
| **NumPy / Pandas** | Procesamiento de datos |
| **SciPy** | Estadísticas e intervalos de confianza |
| **Matplotlib / Seaborn** | Visualización |
| **Optuna** | Optimización bayesiana |
| **Streamlit** | Dashboard interactivo |
| **Pytest** | Tests unitarios |

---

## 📈 Metodología

1. **Modelado**: llegadas Poisson (λ = 40 clientes/hora), servicios exponenciales.
2. **Simulación**: 10 réplicas por configuración, 480 min cada una.
3. **Optimización**: 50 trials de Optuna con presupuesto máximo de 10 ventanillas.
4. **Validación**: comparación con teoría M/M/c.
5. **Análisis**: intervalos de confianza al 95%, tests binomiales.

---

## 📝 Licencia

MIT — Libre para uso académico y comercial.

---

## 👤 Autora

**Olivia Ibanez Mustelier**  
Proyecto de portafolio - Simulación 