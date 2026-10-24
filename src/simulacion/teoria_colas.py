"""
Fórmulas analíticas de teoría de colas M/M/c para validación.
"""
import math


def erlang_c(c, rho):
    """
    Fórmula de Erlang C: probabilidad de que un cliente espere.

    Parámetros
    ----------
    c : int
        Número de servidores.
    rho : float
        Intensidad de tráfico = lambda / (c * mu).
    """
    if rho >= 1:
        return 1.0
    suma = sum((c * rho) ** k / math.factorial(k) for k in range(c))
    ultimo = (c * rho) ** c / math.factorial(c) / (1 - rho)
    return ultimo / (suma + ultimo)


def metricas_mmc(lam, mu, c):
    """
    Métricas analíticas para una cola M/M/c.

    Parámetros
    ----------
    lam : float
        Tasa de llegada (clientes por minuto).
    mu : float
        Tasa de servicio por servidor (clientes por minuto).
    c : int
        Número de servidores.

    Devuelve
    --------
    dict con L, Lq, W, Wq.
    """
    if lam >= c * mu:
        return {"L": float("inf"), "Lq": float("inf"),
                "W": float("inf"), "Wq": float("inf")}

    rho = lam / (c * mu)
    P0 = 1.0 / (
        sum((c * rho) ** k / math.factorial(k) for k in range(c))
        + (c * rho) ** c / math.factorial(c) / (1 - rho)
    )
    Lq = P0 * (c * rho) ** c * rho / (math.factorial(c) * (1 - rho) ** 2)
    L = Lq + c * rho
    Wq = Lq / lam
    W = Wq + 1.0 / mu

    return {"L": L, "Lq": Lq, "W": W, "Wq": Wq, "rho": rho, "P0": P0}


def comparar_con_simulacion(lam_por_plato, mu_por_plato, c_por_plato):
    """
    Compara las métricas analíticas M/M/c con los resultados de la simulación.
    """
    print("\n--- Comparación con teoría de colas M/M/c ---")
    print(f"{'Plato':12s} {'ρ':>6s} {'Wq_teórico':>12s}")
    for plato in lam_por_plato:
        lam = lam_por_plato[plato]
        mu = 1.0 / mu_por_plato[plato]  # convertir tiempo medio a tasa
        c = c_por_plato[plato]
        m = metricas_mmc(lam, mu, c)
        print(f"{plato:12s} {m['rho']:6.3f} {m['Wq']:12.3f}")