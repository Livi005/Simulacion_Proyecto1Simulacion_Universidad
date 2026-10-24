"""
Configuración global de la simulación.
Todos los parámetros en un solo lugar para facilitar experimentos.
"""

# Parámetros globales
TIEMPO_SIMULACION = 480        # minutos (8 horas)
TASA_LLEGADA = 40 / 60         # 40 clientes por hora = clientes por minuto
SEMILLA = 42                   # semilla para reproducibilidad

# Definición de platos
PLATOS = {
    "rollitos":  {"probabilidad": 0.2, "tiempo_medio": 4.0, "ventanillas": 1},
    "pollo":     {"probabilidad": 0.3, "tiempo_medio": 5.0, "ventanillas": 2},
    "arroz":     {"probabilidad": 0.3, "tiempo_medio": 3.0, "ventanillas": 1},
    "empanadas": {"probabilidad": 0.2, "tiempo_medio": 6.0, "ventanillas": 1},
}

# Probabilidades de combinaciones cuando se elige arroz como base
PROB_COMBINACION_ARROZ = {
    "solo": 0.6,
    "arroz_pollo": 0.2,
    "arroz_pollo_empanadas": 0.2,
    "arroz_rollitos": 0.0,  # (por claridad, aunque en el original no se usa)
}