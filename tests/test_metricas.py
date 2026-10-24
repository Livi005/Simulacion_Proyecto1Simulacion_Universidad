from src.simulacion.metricas import intervalo_confianza


def test_intervalo_confianza_basico():
    data = [1.0, 2.0, 3.0, 4.0, 5.0]
    media, li, ls = intervalo_confianza(data)
    assert media == 3.0
    assert li < media < ls


def test_intervalo_confianza_vacio():
    media, li, ls = intervalo_confianza([])
    assert media == 0.0