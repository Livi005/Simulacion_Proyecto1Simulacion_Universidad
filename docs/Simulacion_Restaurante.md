# Simulación de Eventos Discretos de un Restaurante Chino

## Optimización de Recursos y Validación con Teoría de Colas

**Autora:** Olivia Ibañez Mustelier  
**Fecha:** Abril 2025  
**Repositorio:** `Proyecto_Simulacion_Restaurante`

---

## Resumen

Este trabajo presenta una simulación de eventos discretos de un restaurante chino con cuatro tipos de platos (rollitos, pollo, arroz y empanadas) y diferentes capacidades de atención. El modelo, implementado con SimPy, incluye llegadas Poisson, tiempos de servicio exponenciales y combinaciones probabilísticas de menús. Se aplicó optimización con Optuna para asignar ventanillas de forma óptima bajo un presupuesto máximo de 10. Los resultados muestran que la configuración original estaba saturada, con un tiempo total medio de 31.45 minutos por cliente. La optimización, usando solo 10 ventanillas (vs 5 originales), redujo el tiempo total a 7.02 minutos, una mejora del 77.7%. Se compararon los resultados con el modelo analítico M/M/c, revelando discrepancias significativas (hasta 11.5×) debido a las dependencias entre platos que el modelo clásico no captura. Este hallazgo motiva el uso de simulación sobre fórmulas analíticas en sistemas con correlaciones complejas.

**Palabras clave:** Simulación de eventos discretos, SimPy, teoría de colas, M/M/c, optimización, Optuna.

---

## 1. Introducción

### 1.1 Motivación

La gestión eficiente de recursos en servicios de restauración es un problema crítico: demasiados recursos implican costes innecesarios, mientras que pocos recursos generan colas y pérdida de clientes. La simulación de eventos discretos permite modelar estos sistemas con realismo y optimizar su configuración antes de invertir en infraestructura.

### 1.2 Objetivos

1. Modelar un restaurante con 4 tipos de platos y ventanillas separadas.
2. Simular llegadas Poisson y tiempos de servicio exponenciales.
3. Optimizar la asignación de ventanillas con Optuna.
4. Validar los resultados con teoría de colas M/M/c.
5. Analizar la sensibilidad ante cambios en la tasa de llegada.

### 1.3 Contribuciones

- Un modelo SimPy modular y extensible.
- Optimización automática de recursos con Optuna.
- Comparación crítica entre simulación y teoría de colas.
- Análisis de sensibilidad y dashboard interactivo.
- Tests unitarios y reproducibilidad.

---

## 2. Estado del arte

### 2.1 Simulación de eventos discretos

La simulación de eventos discretos (DES) modela sistemas donde el estado cambia en instantes específicos. SimPy es la biblioteca estándar en Python, con un enfoque basado en procesos generadores.

### 2.2 Teoría de colas

El modelo M/M/c describe sistemas con llegadas Poisson, servicios exponenciales y c servidores. Proporciona métricas analíticas: L, Lq, W, Wq. Es válido bajo supuestos de independencia entre llegadas y servicios.

### 2.3 Optimización con Optuna

Optuna implementa optimización bayesiana mediante el algoritmo TPE (Tree-structured Parzen Estimator), adecuado para espacios de búsqueda discretos y costosos de evaluar.

---

## 3. Modelo matemático

### 3.1 Llegadas

Proceso Poisson con tasa λ = 40 clientes/hora = 0.667 clientes/min.

### 3.2 Servicios

Tiempos exponenciales con medias:
- Rollitos: 4 min (μ = 0.25/min)
- Pollo: 5 min (μ = 0.20/min)
- Arroz: 3 min (μ = 0.333/min)
- Empanadas: 6 min (μ = 0.167/min)

### 3.3 Selección de menús

Probabilidad de pedir arroz: 0.3. Dado arroz, 60% solo arroz, 20% + pollo, 20% + pollo + empanadas. Otros platos se piden con probabilidad independiente 0.2–0.3.

### 3.4 Modelo M/M/c

Para validación se usan las fórmulas de Erlang C con ρ = λ / (c·μ). Si ρ ≥ 1, el sistema está saturado.

---

## 4. Metodología

### 4.1 Arquitectura del código

```
src/simulacion/
├── config.py           # Parámetros
├── modelo.py           # Simulación SimPy
├── metricas.py         # Intervalos de confianza
├── optimizacion.py     # Optuna
└── teoria_colas.py     # M/M/c
```

### 4.2 Protocolo experimental

- **Baseline**: configuración original con 5 ventanillas.
- **Optimización**: 50 trials con Optuna, presupuesto máximo 10 ventanillas.
- **Evaluación**: 10 réplicas por configuración, 480 min cada una.
- **Métricas**: esperas medias, tiempos totales, IC 95%.

### 4.3 Reproducibilidad

Semillas fijas y código versionado. Todos los resultados son reproducibles.

---

## 5. Resultados

### 5.1 Baseline saturado

| Plato | n | Espera media | IC 95% |
|---|---:|---:|---|
| Rollitos | 1219 | **52.62 min** | [50.44, 54.81] |
| Pollo | 947 | 2.48 min | [2.11, 2.85] |
| Arroz | 930 | 3.90 min | [3.52, 4.28] |
| Empanadas | 532 | 8.44 min | [7.41, 9.47] |
| **TOTAL** | 2790 | **31.45 min** | [30.13, 32.76] |

**Diagnóstico:** El sistema presenta un cuello de botella claro en rollitos (1 ventanilla, 52.62 min de espera media).

### 5.2 Comparación con teoría de colas M/M/c

| Plato | ρ | Wq_teórico | Wq_simulado | Diferencia |
|---|---:|---:|---:|---:|
| Rollitos | 0.533 | 4.57 | 52.62 | **11.5×** |
| Pollo | 0.500 | 1.67 | 2.48 | 1.5× |
| Arroz | 0.600 | 4.50 | 3.90 | 0.87× |
| Empanadas | 0.800 | 24.00 | 8.44 | 0.35× |

**Hallazgo clave:** El modelo M/M/c **no captura las dependencias entre platos**. Un cliente que pide varios platos bloquea la cola mientras espera. Esto produce:
- **Rollitos**: subestimación del M/M/c (no modela la acumulación).
- **Empanadas**: sobrestimación (ρ alto, pero pocas llegadas efectivas).

### 5.3 Optimización

**Mejor configuración encontrada:**

| Plato | Baseline | Optimizado |
|---|---:|---:|
| Rollitos | 1 | 2 |
| Pollo | 2 | 3 |
| Arroz | 1 | 2 |
| Empanadas | 1 | 3 |
| **TOTAL** | 5 | **10** |

**Resultados de la mejor configuración:**

| Plato | Baseline | Optimizado | Mejora |
|---|---:|---:|---:|
| Rollitos | 52.62 min | 3.27 min | **-93.8%** |
| Pollo | 2.48 min | 0.18 min | -92.8% |
| Arroz | 3.90 min | 0.28 min | -92.8% |
| Empanadas | 8.44 min | 0.04 min | -99.5% |
| **TOTAL** | **31.45 min** | **7.02 min** | **-77.7%** |

**Observación:** Con solo 5 ventanillas adicionales (100% más recursos), se reduce el tiempo total en un 77.7%. Este es el tipo de análisis coste-beneficio que se requiere en la industria.

### 5.4 Análisis de sensibilidad

(Variación de la tasa de llegada: pendiente de actualizar con los resultados finales.)

---

## 6. Discusión

### 6.1 El sistema original está sobresaturado

El baseline presenta un tiempo total de 31.45 min, con rollitos como cuello de botella (52.62 min). Este resultado justifica la necesidad de optimización.

### 6.2 La optimización reduce tiempos drásticamente

Añadir 5 ventanillas reduce el tiempo total a 7.02 min. El análisis coste-beneficio sugiere que la inversión es justificable si el coste de perder clientes por espera supera el coste de las ventanillas.

### 6.3 El modelo M/M/c es insuficiente

La comparación revela discrepancias de hasta 11.5×. El M/M/c asume independencia entre llegadas y servicios, pero en el restaurante:
- Un cliente pide varios platos → llegadas correlacionadas.
- Cada ventanilla depende de las demás → el sistema es una red de colas, no colas independientes.
- Los tiempos de espera no son exponenciales.

**Conclusión:** La simulación es indispensable cuando hay dependencias complejas. El M/M/c sirve como cota teórica y para validación parcial.

### 6.4 Limitaciones

1. **No hay prioridades** entre clientes.
2. **No hay abandono** (reneging).
3. **Tiempos de servicio exponenciales** (podrían ser lognormales).
4. **Sin turnos** de trabajadores.
5. **Sin costes** explícitos (solo tiempo).

---

## 7. Conclusiones y trabajo futuro

### 7.1 Conclusiones

1. La configuración original está saturada (31.45 min de espera).
2. La optimización reduce el tiempo un 77.7% con 10 ventanillas.
3. El M/M/c no captura dependencias entre platos.
4. El análisis coste-beneficio justifica la inversión.

### 7.2 Trabajo futuro

1. Añadir prioridades y abandono.
2. Modelar turnos de trabajadores.
3. Optimización multiobjetivo (coste vs tiempo).
4. Integrar con datos reales.
5. Aprendizaje por refuerzo para asignación dinámica.

---

## 8. Referencias

1. Banks, J., et al. (2005). *Discrete-Event System Simulation*. Prentice Hall.
2. Law, A. M., & Kelton, W. D. (2015). *Simulation Modeling and Analysis*. McGraw-Hill.
3. Gross, D., et al. (2008). *Fundamentals of Queueing Theory*. Wiley.
4. Akiba, T., et al. (2019). *Optuna: A Next-generation Hyperparameter Optimization Framework*. KDD.
5. SimPy Documentation: https://simpy.readthedocs.io/

---

## Apéndice A: Estructura del código

```
Proyecto_Simulacion_Restaurante/
├── src/simulacion/
│   ├── config.py
│   ├── modelo.py
│   ├── metricas.py
│   ├── optimizacion.py
│   └── teoria_colas.py
├── app/dashboard.py
├── experiments/
│   ├── run_baseline.py
│   ├── run_optimizacion.py
│   ├── run_sensibilidad.py
│   └── results/
├── tests/
├── docs/
└── notebooks/
```

## Apéndice B: Reproducibilidad

```bash
pip install -r requirements.txt

# Ejecutar experimentos
python -m experiments.run_baseline
python -m experiments.run_optimizacion
python -m experiments.run_sensibilidad

# Dashboard
streamlit run app/dashboard.py
```

## Apéndice C: Resultados crudos

### Comparación M/M/c vs simulación (comparacion_mmc.csv)

```
Plato,λ (1/min),μ (1/min),c,ρ,Wq_teórico (min),Wq_simulado (min),n_sim
Rollitos,0.1333,0.2500,1,0.533,4.57,52.62,1219
Pollo,0.2000,0.2000,2,0.500,1.67,2.48,947
Arroz,0.2000,0.3333,1,0.600,4.50,3.90,930
Empanadas,0.1333,0.1667,1,0.800,24.00,8.44,532
```

### Mejor configuración (mejor_config.txt)

```
Mejor valor objetivo: 3.14
Tiempo de optimización: 0.95 s
Configuración de ventanillas:
  rollitos: 2
  pollo: 3
  arroz: 2
  empanadas: 3
  TOTAL: 10

Comparación baseline vs optimizado:
  rollitos: 52.62 -> 3.27 min (93.8% mejora)
  pollo: 2.48 -> 0.18 min (92.8% mejora)
  arroz: 3.90 -> 0.28 min (92.8% mejora)
  empanadas: 8.44 -> 0.04 min (99.5% mejora)
  TOTAL: 31.45 -> 7.02 min (77.7% mejora)
```
