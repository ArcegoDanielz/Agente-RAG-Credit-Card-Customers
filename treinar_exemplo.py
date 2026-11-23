"""
Treino do modelo do agente (Credit Card Customers) - alvo: Credit_Limit (regressão).

Rodar na raiz do projeto, dentro do ambiente do kit (mesmas versões do requirements.txt):
    python treinar.py

Lê  : dados/dataset_legivel.csv (formato legível, sem codificar nem escalar)
Gera: modelo/modelo.joblib, modelo/metricas.json, modelo/amostra_conferencia.json
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

BASE = Path(__file__).parent
SEED = 42
ALVO = "Credit_Limit"
NUMERICAS = ["Total_Trans_Amt", "Total_Trans_Ct", "Total_Ct_Chng_Q4_Q1", "Months_on_book"]
CATEGORICAS = ["Card_Category", "Income_Category", "Gender", "Marital_Status"]
ATRIBUTOS = NUMERICAS + CATEGORICAS

df = pd.read_csv(BASE / "dados" / "dataset_legivel.csv")
X, y = df[ATRIBUTOS], df[ALVO]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=SEED)


def novo_pipeline(regressor):
    prep = ColumnTransformer([
        ("num", StandardScaler(), NUMERICAS),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAS),
    ])
    return Pipeline([("prep", prep), ("reg", regressor)])


candidatos = {
    "Regressão Linear Múltipla": (
        LinearRegression(),
        {"reg__fit_intercept": [True, False], "reg__positive": [False, True]},
    ),
    "KNN": (
        KNeighborsRegressor(),
        {"reg__n_neighbors": [5, 7, 9, 11, 15, 21], "reg__weights": ["uniform", "distance"],
         "reg__metric": ["euclidean", "manhattan"]},
    ),
    "MLP": (
        MLPRegressor(random_state=SEED, max_iter=1000, early_stopping=True),
        {"reg__hidden_layer_sizes": [(100,), (50, 50)], "reg__alpha": [0.01]},
    ),
}

resultados = {}
for nome, (reg, grade) in candidatos.items():
    gs = GridSearchCV(novo_pipeline(reg), grade, cv=5, scoring="r2", n_jobs=-1).fit(X_tr, y_tr)
    p = gs.predict(X_te)
    resultados[nome] = {
        "grid": gs, "cv_r2": float(gs.best_score_),
        "r2": float(r2_score(y_te, p)), "mae": float(mean_absolute_error(y_te, p)),
        "rmse": float(np.sqrt(mean_squared_error(y_te, p))), "params": gs.best_params_,
    }
    r = resultados[nome]
    print(f"{nome:28s} cv R²={r['cv_r2']:.4f} | teste R²={r['r2']:.4f} MAE={r['mae']:.2f} "
          f"RMSE={r['rmse']:.2f} | {gs.best_params_}")

melhor = max(resultados, key=lambda n: resultados[n]["cv_r2"])
final = resultados[melhor]["grid"].best_estimator_
print("\nModelo final (melhor na validação cruzada):", melhor)

(BASE / "modelo").mkdir(exist_ok=True)
joblib.dump(final, BASE / "modelo" / "modelo.joblib")

r = resultados[melhor]
metricas = {
    "modelo": melhor,
    "parametros": {k: (list(v) if isinstance(v, tuple) else v) for k, v in r["params"].items()},
    "atributos": ATRIBUTOS,
    "r2_teste": round(r["r2"], 3),
    "mae_teste": round(r["mae"], 2),
    "rmse_teste": round(r["rmse"], 2),
    "r2_validacao_cruzada": round(r["cv_r2"], 3),
    "comparacao_teste": {n: {"r2": round(v["r2"], 3), "mae": round(v["mae"], 2),
                             "rmse": round(v["rmse"], 2)} for n, v in resultados.items()},
    "sklearn_version": sklearn.__version__,
}
(BASE / "modelo" / "metricas.json").write_text(
    json.dumps(metricas, ensure_ascii=False, indent=2), encoding="utf-8")

# Amostra para conferir a PONTE legível -> modelo: 5 linhas de teste (formato legível)
# + a previsão que o modelo deu aqui, no treino.
amostra = [
    {"entrada": {k: (v.item() if hasattr(v, "item") else v) for k, v in linha.items()},
     "previsao_no_treino": float(p)}
    for (_, linha), p in zip(X_te.head(5).iterrows(), final.predict(X_te.head(5)))
]
(BASE / "modelo" / "amostra_conferencia.json").write_text(
    json.dumps(amostra, ensure_ascii=False, indent=1), encoding="utf-8")
print("Arquivos gerados em modelo/.")