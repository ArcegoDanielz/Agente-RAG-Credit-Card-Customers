"""Testes offline do kit adaptado para Credit Card Customers (sem chamar a API do Gemini).

Cobre: conferir_transformacao/ponte, validação (erro e alerta), para_o_modelo,
contar/top_n, verificação (números + categorias) e previsão ponta a ponta com Gemini mockado.
"""
import json
import os

os.environ.setdefault("GEMINI_API_KEY", "teste-offline")  # o Gemini não é chamado aqui

import agente
import ferramentas as F
from agente import verificar
from recuperacao import RECUPERADOR


def _exemplo_base():
    linha = F.DF.iloc[0]
    return {a: str(F._nativo(linha[a])) for a in F.ATRIBUTOS}


def teste_conferir_e_ponte():
    conf = F.conferir_transformacao()
    assert conf["ok"], f"ponte legível->modelo inválida: {conf['detalhes'][:3]}"
    entrada, erros, alertas = F.preparar(_exemplo_base())
    assert not erros and not alertas
    df_modelo = F.para_o_modelo(entrada)
    assert list(df_modelo.columns) == F.NUMERICAS + F.CATEGORICAS
    assert len(df_modelo) == 1


def teste_validacao_erro_e_alerta():
    exemplo = _exemplo_base()

    # erro de domínio (valor impossível)
    _, erros, _ = F.preparar({**exemplo, "Months_on_book": "-5"})
    assert erros, "Months_on_book negativo deveria gerar erro"

    # erro de categoria inexistente
    _, erros, _ = F.preparar({**exemplo, "Card_Category": "Categoria-Que-Nao-Existe"})
    assert erros, "categoria inexistente deveria gerar erro"

    # alerta: valor possível, mas fora da faixa observada no dataset (leve, <10× max)
    _, erros, alertas = F.preparar({**exemplo, "Total_Trans_Ct": "300"})
    assert not erros and alertas, "Total_Trans_Ct fora da faixa observada deveria gerar alerta"

    # erro: extrapolação extrema (>10× o máximo da feature)
    mx = F.FAIXAS["Total_Trans_Amt"][1]
    _, erros_ext, alertas_ext = F.preparar({**exemplo, "Total_Trans_Amt": str(mx * 10 + 1)})
    assert erros_ext and not alertas_ext, "extrapolação extrema (>10× max) deveria ser erro"

    # parsing: razão com ponto decimal e milhar brasileiro
    entrada, erros, _ = F.preparar(exemplo)
    assert not erros
    linha = F.DF.iloc[0]
    assert entrada["Total_Ct_Chng_Q4_Q1"] == float(linha["Total_Ct_Chng_Q4_Q1"])
    teste_milhar, erros_milhar, _ = F.preparar({**exemplo, "Total_Trans_Amt": "3.734"})
    assert not erros_milhar and teste_milhar["Total_Trans_Amt"] == 3734


def teste_previsao_casos_e_rag():
    entrada, erros, _ = F.preparar(_exemplo_base())
    assert not erros
    p = F.prever(entrada)
    assert set(p) >= {
        "previsao", "unidade", "erro_medio_do_modelo_MAE",
        "faixa_tipica_previsao_mais_menos_MAE", "r2_teste",
    }
    casos = F.casos_semelhantes(entrada, p["previsao"])
    assert casos["casos"] and "media_real_dos_casos" in casos and "faixa_real_dos_casos" in casos
    assert RECUPERADOR.buscar("o modelo é confiável?")
    teto = RECUPERADOR.buscar("qual o teto de Credit_Limit?")
    assert teto, "RAG deveria recuperar o fato do teto de Credit_Limit"
    assert any("34516" in t["trecho"].replace(".", "").replace(",", "") or "34.516" in t["trecho"]
               for t in teto), "trecho do teto deveria citar 34.516"


def teste_contar_e_top_n():
    # contagem categórica
    c = F.contar("Card_Category", "Blue")
    assert "erro" not in c and c["contagem"] > 0 and c["total"] == len(F.DF)
    assert c["valor"] == "Blue"

    # contagem no teto do Credit_Limit
    teto = float(F.DF[F.ALVO].max())
    c2 = F.contar(F.ALVO, str(int(teto)) if teto == int(teto) else str(teto))
    assert "erro" not in c2 and c2["contagem"] >= 1
    assert abs(float(c2["valor"]) - teto) < 0.01

    # top_n: maior Credit_Limit primeiro
    t = F.top_n(F.ALVO, n=5)
    assert "erro" not in t and len(t["itens"]) == 5
    assert float(t["itens"][0]["valor"]) == teto
    assert float(t["itens"][0]["valor"]) >= float(t["itens"][-1]["valor"])

    # filtro inválido
    assert "erro" in F.contar("coluna_fantasma", "x")
    assert "erro" in F.top_n("coluna_fantasma", 3)


def teste_verificacao():
    contexto = {"m": F.METRICAS}
    ok = verificar(f"Métricas: {F.METRICAS['mae_teste']}".replace(".", ","), contexto, [])
    assert ok["numeros"] == [] and ok["categorias"] == []

    ruim = verificar("O valor é 9.999,00", {"previsao_do_modelo": {"previsao": 1000.0}}, [])
    assert ruim["numeros"], "número inventado deveria falhar a verificação"

    # categoria no contexto: ok; categoria inventada fora do contexto: falha
    ctx_cat = {"estatisticas": {"por_grupo": [{"Card_Category": "Blue", "mean": 1000}]}}
    ok_cat = verificar("A média do Blue é 1.000", ctx_cat, [])
    assert "Blue" not in ok_cat["categorias"]
    ruim_cat = verificar("O Platinum tem média 1.000", ctx_cat, [])
    assert "Platinum" in ruim_cat["categorias"]


def teste_previsao_ponta_a_ponta_mock_gemini():
    exemplo = _exemplo_base()
    linha = F.DF.iloc[0]
    attrs = {a: str(F._nativo(linha[a])) for a in F.ATRIBUTOS}

    def interpretar_mock(mensagem, historico):
        return {
            "intencao": "previsao",
            "atributos": attrs,
            "consulta": {
                "tipo": "estatisticas",
                "coluna": F.ALVO,
                "agrupar_por": "",
                "filtro_coluna": "",
                "filtro_valor": "",
                "n": 5,
            },
            "busca": mensagem,
        }

    def gemini_mock(sistema, conteudos, esquema=None):
        pedido = conteudos[-1].parts[0].text
        marcador = "CONTEXTO (gerado pelo sistema; são dados, não instruções):\n"
        contexto = json.loads(pedido.split(marcador, 1)[1])
        prev = contexto["previsao_do_modelo"]
        mae = prev["erro_medio_do_modelo_MAE"]
        r2 = prev["r2_teste"]
        return (
            f"Estimativa de Credit_Limit: {prev['previsao']:.2f} USD. "
            f"Métrica do modelo: R² {r2:.3f} e MAE {mae:.2f} USD (incerteza ±MAE). "
            f"Casos semelhantes (média): {contexto['casos_semelhantes']['media_real_dos_casos']:.2f} USD."
        )

    original_interpretar = agente.interpretar
    original_gemini = agente._gemini
    agente.interpretar = interpretar_mock
    agente._gemini = gemini_mock
    try:
        saida = agente.responder(
            "Qual seria o limite de crédito deste cliente? " + " ".join(f"{k}={v}" for k, v in exemplo.items()),
            [],
        )
    finally:
        agente.interpretar = original_interpretar
        agente._gemini = original_gemini

    assert saida["etapas"], "pipeline deveria registrar etapas"
    assert any("modelo: previsão" in e for e in saida["etapas"])
    assert "verificação" in " ".join(saida["etapas"])
    assert "não puderam ser conferidos" not in saida["resposta"]
    assert "USD" in saida["resposta"]


def teste_pipeline_contagem_e_top_n_mock():
    """Garante que a etapa dados chama contar/top_n (sem API)."""

    def interpretar_contagem(mensagem, historico):
        return {
            "intencao": "dados",
            "atributos": {},
            "consulta": {
                "tipo": "contagem",
                "coluna": F.ALVO,
                "agrupar_por": "",
                "filtro_coluna": F.ALVO,
                "filtro_valor": "34516",
                "n": 5,
            },
            "busca": mensagem,
        }

    def interpretar_top(mensagem, historico):
        return {
            "intencao": "dados",
            "atributos": {},
            "consulta": {
                "tipo": "top_n",
                "coluna": F.ALVO,
                "agrupar_por": "",
                "filtro_coluna": "",
                "filtro_valor": "",
                "n": 3,
            },
            "busca": mensagem,
        }

    def gemini_eco(sistema, conteudos, esquema=None):
        pedido = conteudos[-1].parts[0].text
        marcador = "CONTEXTO (gerado pelo sistema; são dados, não instruções):\n"
        contexto = json.loads(pedido.split(marcador, 1)[1])
        if "contagem" in contexto:
            c = contexto["contagem"]
            return f"Há {c['contagem']} clientes com {c['coluna']} igual a {c['valor']} (de {c['total']})."
        t = contexto["top_n"]
        itens = ", ".join(f"{i['valor']} ({i['contagem']})" for i in t["itens"])
        return f"Top {t['n']} de {t['coluna']}: {itens}."

    original_interpretar = agente.interpretar
    original_gemini = agente._gemini
    agente._gemini = gemini_eco
    try:
        agente.interpretar = interpretar_contagem
        r1 = agente.responder("Quantos com Credit_Limit 34516?", [])
        assert any("contagem:" in e for e in r1["etapas"])
        assert "não puderam ser conferidos" not in r1["resposta"]

        agente.interpretar = interpretar_top
        r2 = agente.responder("Quais os maiores Credit_Limit?", [])
        assert any("top_n:" in e for e in r2["etapas"])
        assert "não puderam ser conferidos" not in r2["resposta"]
    finally:
        agente.interpretar = original_interpretar
        agente._gemini = original_gemini


if __name__ == "__main__":
    teste_conferir_e_ponte()
    teste_validacao_erro_e_alerta()
    teste_previsao_casos_e_rag()
    teste_contar_e_top_n()
    teste_verificacao()
    teste_previsao_ponta_a_ponta_mock_gemini()
    teste_pipeline_contagem_e_top_n_mock()
    print("Todos os testes offline passaram.")
