"""ESP-14 QA (A187, 28/12/2026): teste baseado em lista de verificação.

ISTQB CTFL v4.0, seção 4.4.3. Regra central: números publicados.
Lista: total dos anos fechados; parcial de 2026 separado do ano fechado;
divergência contra o declarado exposta; crescimento jan-set conferido;
decisões somam públicas e privadas; avisos declaram o que não se afirma.
Cobertura declarada: 6 itens da lista, todos exercitados abaixo.
"""


def test_lista_de_verificacao_das_metricas(metricas):
    assert metricas["total_anos_fechados_2021_2025"] == 1544
    assert metricas["serie_anual"][-1]["periodo"] == "jan-set"
    assert metricas["divergencia_soma_vs_declarado"] == 3
    assert metricas["crescimento_jan_set_2026_pct"] == 31.78
    decisoes = metricas["decisoes_publicas"] + metricas["decisoes_privadas"]
    assert decisoes == metricas["decisoes_total"]
    assert "PARCIAL" in " ".join(metricas["avisos"])
