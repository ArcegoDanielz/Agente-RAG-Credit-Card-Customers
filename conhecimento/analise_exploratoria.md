# Base de conhecimento: análise do trabalho de predição de limite de crédito

## Sobre o dataset
O dataset utilizado é o Credit Card Customers, com 10.127 registros de clientes. Cada linha representa um cliente e o alvo da modelagem é a coluna Credit_Limit (limite de crédito), em dólares (USD). O Credit_Limit varia de 1.438,30 a 34.516,00 USD, com média de 8.631,95 USD e mediana de 4.549,00 USD.

O maior Credit_Limit observado no dataset é 34.516 USD: esse é o teto do dataset. Não há cliente com limite de crédito acima de 34.516.

## Atributos usados pelo modelo
O modelo usa 8 atributos de entrada (os demais campos do CSV podem ser consultados em análises estatísticas, mas não entram na predição):
- Numéricos: Total_Trans_Amt (valor total das transações, 510 a 18.484; média 4.404,09; mediana 3.899), Total_Trans_Ct (quantidade total de transações, 10 a 139; média 64,86; mediana 67), Total_Ct_Chng_Q4_Q1 (variação da quantidade de transações Q4/Q1, razão de 0,000 a 3,714; média 0,71; mediana 0,702) e Months_on_book (meses de relacionamento, 13 a 56; média 35,93; mediana 36).
- Categóricos: Card_Category (categoria do cartão), Income_Category (faixa de renda anual), Gender (gênero) e Marital_Status (estado civil).

## Métricas do modelo
As métricas abaixo correspondem a modelo/metricas.json.
- Modelo selecionado: MLP Regressor, avaliado em divisão de teste com R² = 0,581, MAE = 3.942,30 USD e RMSE = 5.891,16 USD.
- Comparação no teste: Regressão Linear Múltipla (R² = 0,563; MAE = 4.096,79 USD; RMSE = 6.013,20 USD), KNN Regressor (R² = 0,537; MAE = 4.125,92 USD; RMSE = 6.189,20 USD) e MLP Regressor (R² = 0,581; MAE = 3.942,30 USD; RMSE = 5.891,16 USD).

## Achados da análise exploratória (fatos do dataset)
- Correlação das variáveis numéricas do modelo com Credit_Limit (coeficiente de Pearson): Total_Trans_Amt = 0,172; Total_Trans_Ct = 0,076; Months_on_book = 0,008; Total_Ct_Chng_Q4_Q1 = -0,002. Entre os atributos de entrada, o valor transacionado tem a maior associação linear com o limite, mas as correlações individuais são baixas.
- Credit_Limit médio por Card_Category: Blue = 7.363,78 USD (9.436 clientes, mediana 4.105,00); Silver = 25.277,84 USD (555, mediana 29.808,00); Gold = 28.416,37 USD (116, mediana 34.516,00); Platinum = 30.283,45 USD (20, mediana 34.516,00). Cartões Gold e Platinum concentram-se nos limites mais altos.
- Credit_Limit médio por Income_Category: Less than $40K = 3.754,40 USD (3.561 clientes, mediana 2.766,00); $40K - $60K = 5.462,26 USD (1.790, mediana 3.682,00); $60K - $80K = 10.758,77 USD (1.402, mediana 7.660,00); $80K - $120K = 15.809,89 USD (1.535, mediana 12.830,00); $120K + = 19.717,32 USD (727, mediana 18.442,00); Unknown = 9.516,58 USD (1.112, mediana 6.380,00). O limite tende a crescer com a faixa de renda.
- Credit_Limit médio por Gender: F = 5.023,85 USD (5.358 clientes, mediana 3.048,00); M = 12.685,67 USD (4.769, mediana 8.902,00).
- Credit_Limit médio por Marital_Status: Married = 8.076,66 USD (4.687 clientes, mediana 4.234,00); Single = 8.999,68 USD (3.943, mediana 4.712,00); Divorced = 9.358,57 USD (748, mediana 5.119,50); Unknown = 9.445,28 USD (749, mediana 5.222,00).

## Limitações
- O limite de crédito estimado depende muito de Card_Category e Income_Category; mudanças nessas variáveis podem alterar bastante a previsão.
- Há poucos clientes com cartão Gold (116) e Platinum (20) no dataset, o que torna as estimativas para essas categorias menos representativas e mais incertas.
- O modelo tem erro médio absoluto (MAE) de 3.942,30 USD no teste; previsões pontuais devem ser interpretadas com essa margem de incerteza e comparadas a casos semelhantes quando disponíveis.
