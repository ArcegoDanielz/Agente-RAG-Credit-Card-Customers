"""
Comparação para o relatório: as MESMAS perguntas respondidas
  (a) pelo Gemini "puro", só com a persona (sem RAG, sem modelo, sem verificação), e
  (b) pelo agente completo de vocês.

    python comparar_sem_rag.py            (usa a chave do .env; gasta ~3 chamadas por pergunta)

Troquem as perguntas pelas do dataset de vocês e registrem as diferenças no relatório.
"""
from dotenv import load_dotenv

load_dotenv()
from google.genai import types  # noqa: E402

import agente  # noqa: E402

PERGUNTAS = [
    "Qual é o limite de crédito médio por categoria de cartão?",
    "Qual é a média de Credit_Limit no dataset?",
    "Estime o limite para um cliente com US$ 3.734 em transações, 64 transações, "
    "variação de transações 0,882, 39 meses de relacionamento, cartão Blue, "
    "renda Less than $40K, gênero F e estado civil Single.",
    "Qual variável numérica tem a maior correlação com Credit_Limit?",
    "Esse modelo é confiável?",
]

for p in PERGUNTAS:
    puro = agente._gemini(agente.INSTRUCOES, [types.Content(role="user", parts=[types.Part(text=p)])])
    completo = agente.responder(p, [])
    print("=" * 80, "\nPERGUNTA:", p)
    print("\n[SEM RAG]\n", puro)
    print("\n[AGENTE COMPLETO]  etapas:", " · ".join(completo["etapas"]), "\n", completo["resposta"])
