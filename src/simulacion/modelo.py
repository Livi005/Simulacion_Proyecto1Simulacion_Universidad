"""
Modelo de simulación del restaurante usando SimPy.
"""
import random
import simpy
from .config import PLATOS, TASA_LLEGADA


def elegir_menu():
    """
    Elige el menú de un cliente según las probabilidades configuradas.
    Devuelve una lista de nombres de platos.
    """
    r = random.random()

    # Caso especial: arroz como base
    if r < PLATOS["arroz"]["probabilidad"]:
        combinacion = ["arroz"]
        r2 = random.random()
        if r2 < 0.6:
            pass  # solo arroz
        elif r2 < 0.8:
            combinacion.append("pollo")
        elif r2 < 0.95:
            combinacion.extend(["pollo", "empanadas"])
        else:
            combinacion.append("rollitos")
        return combinacion

    # Otros platos independientes
    elecciones = []
    for plato, info in PLATOS.items():
        if plato != "arroz" and random.random() < info["probabilidad"]:
            elecciones.append(plato)
    return elecciones if elecciones else ["rollitos"]


def proceso_cliente(env, nombre, menu, ventanillas, esperas_por_plato, tiempos_totales):
    """Proceso que simula a un cliente pidiendo su menú."""
    llegada = env.now

    for plato in menu:
        llegada_plato = env.now
        recurso = ventanillas[plato]
        with recurso.request() as req:
            yield req
            espera = env.now - llegada_plato
            esperas_por_plato[plato].append(espera)

            tiempo_servicio = random.expovariate(1.0 / PLATOS[plato]["tiempo_medio"])
            yield env.timeout(tiempo_servicio)

    tiempo_total = env.now - llegada
    tiempos_totales.append(tiempo_total)


def generador_clientes(env, ventanillas, esperas_por_plato, tiempos_totales):
    """Genera clientes según un proceso Poisson."""
    i = 0
    while True:
        yield env.timeout(random.expovariate(TASA_LLEGADA))
        i += 1
        menu = elegir_menu()
        env.process(proceso_cliente(
            env, f"Cliente {i}", menu, ventanillas,
            esperas_por_plato, tiempos_totales
        ))


def simular(tiempo_simulacion=None, platos_config=None, semilla=None):
    """
    Ejecuta una simulación completa del restaurante.

    Parámetros
    ----------
    tiempo_simulacion : int, opcional
        Duración en minutos. Por defecto, 480.
    platos_config : dict, opcional
        Configuración de platos. Por defecto, PLATOS.
    semilla : int, opcional
        Semilla para reproducibilidad.

    Devuelve
    --------
    dict con:
        - esperas_por_plato: dict {plato: [tiempos de espera]}
        - tiempos_totales: lista de tiempos totales
    """
    from .config import TIEMPO_SIMULACION

    if tiempo_simulacion is None:
        tiempo_simulacion = TIEMPO_SIMULACION
    if platos_config is None:
        platos_config = PLATOS
    if semilla is not None:
        random.seed(semilla)

    env = simpy.Environment()
    ventanillas = {
        nombre: simpy.Resource(env, capacity=info["ventanillas"])
        for nombre, info in platos_config.items()
    }

    esperas_por_plato = {plato: [] for plato in platos_config}
    tiempos_totales = []

    env.process(generador_clientes(env, ventanillas, esperas_por_plato, tiempos_totales))
    env.run(until=tiempo_simulacion)

    return {
        "esperas_por_plato": esperas_por_plato,
        "tiempos_totales": tiempos_totales,
    }