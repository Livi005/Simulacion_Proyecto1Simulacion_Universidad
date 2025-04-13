import simpy
import random
import numpy as np
import matplotlib.pyplot as plt
import scipy.stats as stats

TIEMPO_SIMULACION = 480 

platos = {
    'rollitos': {'probabilidad': 0.2, 'tiempo_medio': 4, 'ventanillas': 1},
    'pollo': {'probabilidad': 0.3, 'tiempo_medio': 5, 'ventanillas': 2},
    'arroz': {'probabilidad': 0.3, 'tiempo_medio': 3, 'ventanillas': 2},
    'empanadas': {'probabilidad': 0.2, 'tiempo_medio': 6, 'ventanillas': 1}
}

esperas_por_plato = {plato: [] for plato in platos}
tiempos_totales = []

def elegir_menus():
    r = random.random()
    if r < platos['arroz']['probabilidad']:
        combinacion = ['arroz']
        r2 = random.random()
        if r2 < 0.6:
            combinacion.append('pollo')
        elif r2 < 0.8:
            combinacion.extend(['pollo', 'empanadas'])
        else:
            combinacion.append('rollitos')
        return combinacion
    else:
        elecciones = []
        for plato, info in platos.items():
            if plato != 'arroz' and random.random() < info['probabilidad']:
                elecciones.append(plato)
        return elecciones if elecciones else ['rollitos']

def proceso_cliente(env, nombre, menu, ventanillas):
    llegada = env.now
    for plato in menu:
        llegada_plato = env.now
        recurso = ventanillas[plato]
        with recurso.request() as req:
            yield req
            espera = env.now - llegada_plato
            esperas_por_plato[plato].append(espera)
            tiempo_servicio = random.expovariate(1.0 / platos[plato]['tiempo_medio'])
            yield env.timeout(tiempo_servicio)
    tiempo_total = env.now - llegada
    tiempos_totales.append(tiempo_total)

def generador_clientes(env, ventanillas):
    i = 0
    while True:
        yield env.timeout(random.expovariate(20 / 60)) 
        i += 1
        menu = elegir_menus()
        env.process(proceso_cliente(env, f'Cliente {i}', menu, ventanillas))

# SIMULACIÓN 
env = simpy.Environment()
ventanillas = {nombre: simpy.Resource(env, capacity=info['ventanillas']) for nombre, info in platos.items()}
env.process(generador_clientes(env, ventanillas))
env.run(until=TIEMPO_SIMULACION)

# VISUALIZACIÓN
for plato, esperas in esperas_por_plato.items():
    if esperas:
        plt.figure()
        plt.hist(esperas, bins=20, color='skyblue', edgecolor='black')
        plt.title(f'Tiempos de espera para {plato}')
        plt.xlabel('Tiempo de espera (minutos)')
        plt.ylabel('Frecuencia')
        plt.grid(True)
        plt.savefig(f'espera_{plato}.png')
        plt.close()

plt.figure()
plt.hist(tiempos_totales, bins=20, color='lightgreen', edgecolor='black')
plt.title('Tiempo total en el restaurante')
plt.xlabel('Tiempo total (minutos)')
plt.ylabel('Frecuencia')
plt.grid(True)
plt.savefig('tiempo_total.png')
plt.close()

def calcular_intervalo_confianza(data, confianza=0.95):
    n = len(data)
    media = np.mean(data)
    sem = stats.sem(data)
    h = sem * stats.t.ppf((1 + confianza) / 2., n-1)
    return media, media - h, media + h

print("\n--- Estadísticas por plato ---")
for plato, esperas in esperas_por_plato.items():
    if esperas:
        media, li, ls = calcular_intervalo_confianza(esperas)
        print(f"{plato.capitalize()}: Media = {media:.2f} min, IC 95% = [{li:.2f}, {ls:.2f}]")

media_total, li_total, ls_total = calcular_intervalo_confianza(tiempos_totales)
print(f"\nTiempo total en el restaurante: Media = {media_total:.2f} min, IC 95% = [{li_total:.2f}, {ls_total:.2f}]")
