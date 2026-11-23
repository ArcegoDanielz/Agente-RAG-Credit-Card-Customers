# Base de conhecimento: análise do trabalho de predição de limite de crédito

## Sobre o dataset
O dataset utilizado é o Credit Card Customers, reunindo informações demográficas, de relacionamento bancário e de uso de cartão de crédito de clientes. Cada linha representa um cliente e o alvo da modelagem é a coluna Credit_Limit (limite de crédito em valor numérico contínuo). Na preparação dos dados, foram removidos o identificador CLIENTNUM, a variável Avg_Open_To_Buy (por causar Data Leakage em relação ao limite de crédito) e colunas residuais de Naive_Bayes_Classifier, restando apenas as variáveis preditoras limpas para treinar os modelos em divisão 80/20 (random_state=42).

## Descrição das colunas
- Credit_Limit: limite de crédito do cliente (variável-alvo y do problema de regressão).
- Demais colunas numéricas (X): variáveis contínuas/inteiras de perfil e movimentação do cliente após a limpeza (como idade, renda, transações, utilização etc., exceto as removidas), padronizadas com StandardScaler dentro do pré-processamento.
- Demais colunas categóricas (X): variáveis qualitativas do cliente (como escolaridade, estado civil, categoria de cartão, etc.), codificadas com OneHotEncoder(handle_unknown='ignore', sparse_output=False).
- Colunas removidas na limpeza: CLIENTNUM (identificador sem poder preditivo), Avg_Open_To_Buy (risco de vazamento de dados / Data Leakage) e colunas contendo Naive_Bayes_Classifier (ruído estrutural de classificadores anteriores).

## Principais achados da análise exploratória
- A remoção de Avg_Open_To_Buy e das colunas Naive_Bayes_Classifier foi essencial para evitar vazamento de dados e ruídos que distorceriam a generalização em um cenário real de regressão.
- As relações entre o perfil/comportamento do cliente e o Credit_Limit envolvem padrões não-lineares relevantes, o que explica a diferença de desempenho entre abordagens lineares/baseadas em distância e redes neurais.
- No conjunto de teste (20%), o MLP Regressor alcançou os melhores resultados (R² = 0,8501, RMSE = 3522,56, MAE = 1855,55), superando a Regressão Linear Múltipla (R² = 0,6585, RMSE = 5317,11, MAE = 3759,08) e o KNN Regressor (R² = 0,5927, RMSE = 5806,78, MAE = 3702,57).
- A avaliação considera métricas quantitativas (R², RMSE e MAE), gráficos de dispersão (valores reais vs. preditos) e análise de resíduos (y_real - y_pred) para verificar o comportamento dos erros

## Sobre o modelo
O modelo de melhor desempenho foi o MLP Regressor (rede neural artificial com random_state=42, max_iter=1000, early_stopping=True), avaliado em grade com GridSearchCV (cv=5, scoring='r2', n_jobs=-1) testando arquiteturas como (100,) e (50, 50), ativação relu e alpha=0.01, dentro de um Pipeline com ColumnTransformer (StandardScaler para numéricas e OneHotEncoder para categóricas). Ele foi comparado no mesmo pipeline e validação cruzada de 5 dobras com Regressão Linear Múltipla e KNN Regressor.
O MLP Regressor combina transformações lineares e ativações não-lineares (relu) para aproximar superfícies complexas entre variáveis comportamentais/demográficas e o limite de crédito, mas exige pré-processamento adequado (como escalonamento) e ajuste de hiperparâmetros para evitar overfitting ou convergência instável.

## Limitações
- O modelo aprende a partir de um recorte estático do dataset Credit Card Customers; mudanças macroeconômicas, políticas de crédito do banco ou inflação ao longo do tempo podem exigir retreinamento.
- Categorias inéditas em variáveis categóricas no momento da inferência são tratadas com handle_unknown='ignore', o que evita falhas de execução, mas pode reduzir precisão em casos atípicos.
- Como o modelo apresenta erro médio absoluto em torno de MAE ≈ 1855,55 no teste, previsões pontuais devem sempre vir acompanhadas das métricas de erro e da análise de resíduos para contextualizar a incerteza.
