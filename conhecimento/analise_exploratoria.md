# Base de conhecimento: análise do trabalho de predição de limite de crédito

## Sobre o dataset
O dataset utilizado é o Credit Card Customers. Cada linha representa um cliente e o alvo da modelagem é a coluna Credit_Limit, em dólares (USD). O agente usa dados demográficos e de relacionamento/uso do cartão para estimar o limite de crédito.

## Atributos usados pelo modelo
- Numéricos: Total_Trans_Amt (valor total das transações), Total_Trans_Ct (quantidade total de transações), Total_Ct_Chng_Q4_Q1 (variação da quantidade de transações entre Q4 e Q1) e Months_on_book (meses de relacionamento com o banco).
- Categóricos: Card_Category (categoria do cartão), Income_Category (faixa de renda), Gender (gênero) e Marital_Status (estado civil).

## Métricas do modelo
As métricas abaixo correspondem a modelo/metricas.json.
- Modelo selecionado: MLP Regressor, avaliado em divisão de teste com R² = 0,581, MAE = 3942,30 USD e RMSE = 5891,16 USD.
- Comparação no teste: Regressão Linear Múltipla (R² = 0,563; MAE = 4096,79 USD; RMSE = 6013,20 USD), KNN Regressor (R² = 0,537; MAE = 4125,92 USD; RMSE = 6189,20 USD) e MLP Regressor (R² = 0,581; MAE = 3942,30 USD; RMSE = 5891,16 USD).

## Limitações
- O limite de crédito estimado depende muito de Card_Category e Income_Category; mudanças nessas variáveis podem alterar bastante a previsão.
- Há poucos clientes com cartão Gold e Platinum no dataset, o que torna as estimativas para essas categorias menos representativas e mais incertas.
