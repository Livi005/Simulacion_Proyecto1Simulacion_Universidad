from src.simulacion.teoria_colas import metricas_mmc


def test_mmc_estable():
    m = metricas_mmc(lam=0.3, mu=1.0, c=1)
    assert m["Wq"] > 0
    assert m["rho"] < 1


def test_mmc_saturado():
    m = metricas_mmc(lam=2.0, mu=1.0, c=1)
    assert m["Wq"] == float("inf")