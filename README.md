# ProjetoAvaliativo_PauloRodrigoZanin_T8

Projeto avaliativo final do módulo "Manipulação de Dados com Python e SQL" do curso de "Análise da Dados com Python" do SCTEC/SENAI - Turma 8.

# Problema

Como transformar grandes volumes de dados operacionais do varejo, frequentemente inconsistentes e desestruturados, em informações confiáveis e reproduzíveis, garantindo a integração, a qualidade e a rastreabilidade dos dados para análise?

# Objetivo

Construir um pipeline em Python e PostgreSQL que baixe dados de um repositório público da internet, preserve os registros originais na camada Raw, transforme e modele os registros na camada Silver e produza métricas e gráficos de negócio na camada Gold.

# Perguntas de negócio:

1-Quais são as 5 lojas com maior receita líquida no período?

2-Quais são os 10 itens com maior quantidade líquida vendida?

3-Qual mês apresentou a maior receita líquida?

4-Quais são as 5 categorias com maior receita líquida?

5-Qual loja comercializou a maior diversidade de itens distintos?

6-Quais categorias apresentaram o maior volume de devoluções (item_cnt_day negativo)?

# Fonte dos dados

Kaggle — Predict Future Sales: https://www.kaggle.com/competitions/competitive-data-science-predict-future-sales

# Ambientes de Desenvolvimento

VS Code, PostgreSQL e Jupyter Notebook dentro do VS Code.

# Linguagens de Programação

Python e SQL

# Bibliotecas

ipykernel, ipython, jupyterlab, kagglehub, matplotlib, pandas, psycopg2-binary, python-dotenv

# Estrutura do Projeto (Medallion)

Fase_0 (Preparação): Criação da estrutura da base dados em SQL.

Fase_1 (Raw): Cópia fiel dos registros dentro do escopo do projeto. 

Fase_2 (Silver): Dados limpos, tipados e relacionados no PostgreSQL.

Fase_3 (Gold): Métricas, agregações, tabelas/VIEWs analíticas e gráficos.

# Instruções de Execução

1-Configurar as credenciais do PostgreSQL no arquivo .env (usar o arquivo .env.example como modelo)

2-Executar o script 0_criar_banco.sql

3-Executar o script 1_extrair.py

4-Executar o script 2_transformar.py

5-Executar o notebook 3_analise.ipynb

Obs.: Os scripts config.py e banco.py são módulos auxiliares e os demais scripts em SQL (verificar_*.sql) são só para verificação de criação e/ou preenchimento de tabelas.

# Fase 0 (Preparação)

Nesta fase foi criado o banco de dados PostgreSQL por meio do script 0_criar_banco.sql, contendo oito tabelas organizadas em duas camadas: Raw e Silver. A camada Raw foi estruturada para armazenar os dados originais, enquanto a camada Silver foi desenvolvida com os tipos de dados pré-definidos, chaves primárias, estrangeiras e restrições de integridade. Também foram desenvolvidos os arquivos config.py e banco.py, responsáveis pelas configurações gerais do projeto e pelo gerenciamento das conexões e operações com o PostgreSQL.

# Fase 1 (Raw)

Nesta fase foi desenvolvido o script 1_extrair.py, responsável por automatizar o download dos dados da competição Predict Future Sales, disponível na plataforma Kaggle. Foram lidos e processados os quatro arquivos CSV da competição (sales_train.csv, items.csv, item_categories.csv e shops.csv) e seus registros foram carregados nas respectivas tabelas da camada Raw. Para otimizar o processamento, os arquivos foram lidos em blocos (chunks) de 100.000 registros. Além disso, no arquivo sales_train.csv, foram mantidos somente os registros referentes aos 12 primeiros blocos mensais, conforme orientações para elaboração deste projeto avaliativo. Os dados foram armazenados sem alterações em seus valores originais, permitindo sua utilização nas transformações da fase seguinte.

# Fase 2 (Silver)

Nesta fase foi desenvolvido o script 2_transformar.py, responsável pela transformação dos dados da camada Raw para a camada Silver. Foram realizadas a conversão dos campos para os tipos de dados pré-definidos, a padronização dos nomes de lojas, itens e categorias, a eliminação de registros duplicados e a verificação da integridade referencial entre as tabelas. Também foi calculada a receita por registro (receita_linha), multiplicando o preço unitário pela quantidade comercializada. Os valores negativos de quantidade foram preservados, pois representam devoluções ou ajustes. No entanto, é importante mencionar que a eliminação de duplicatas foi realizada conforme a restrição UNIQUE (data_venda, shop_id, item_id) estabelecida nas orientações para elaboração deste projeto avaliativo, na qual é mantida a primeira ocorrência de cada combinação. Esta restrição pode eliminar transações legítimas realizadas no mesmo dia, incluindo vendas com preços diferentes e devoluções. Foram identificados 11 registros duplicados, sendo observado apenas um caso de devolução descartada erroneamente (como sendo duplicata). Por ser somente uma linha de devolução eliminada, considerou-se que os resultados finais não serão impactados de forma significativa, e não alteram as respostas para as 6 perguntas de negócio que este projeto deve responder. Por isso, optou-se por respeitar as restrições estabelecidas para este projeto avaliativo, e apenas documentar este pequeno erro na eliminação de duplicatas. 

# Fase 3 (Gold)

Nesta fase foi desenvolvido o notebook 3_analise.ipynb, responsável por realizar as análises dos dados armazenados na camada Silver e responder às seis perguntas de negócio propostas para este projeto avaliativo. Inicialmente, foram criadas duas tabelas agregadas no PostgreSQL (gold_sales_monthly_shop e gold_sales_monthly_shop_category_item) e duas VIEWs analíticas (vw_gold_category_performance e vw_gold_shop_diversity), utilizando consultas SQL com JOIN e GROUP BY. A partir dessas estruturas, foram realizadas seis análises relacionadas ao desempenho das lojas, aos itens com maior quantidade líquida vendida, à evolução mensal da receita, às categorias com maior receita, à diversidade de itens comercializados pelas lojas e ao volume de devoluções por categoria. Os resultados permitiram identificar, por exemplo, que a loja Москва ТЦ "Семеновский" apresentou a maior receita líquida no período analisado, que dezembro de 2013 apresentou a maior receita mensal e que a categoria Игры PC - Стандартные издания apresentou o maior volume de devoluções. Por fim, foram elaborados gráficos para representar os resultados das seis análises, facilitando a comparação e a interpretação das informações obtidas.

# Considerações Finais

O desenvolvimento deste projeto permitiu implementar um pipeline de dados utilizando Python e PostgreSQL, contemplando as etapas de extração, armazenamento, transformação e análise de dados, conforme a arquitetura Medallion. A partir dos dados disponibilizados pelo Kaggle, foi possível construir uma estrutura organizada de armazenamento, realizar o tratamento e a padronização dos registros e desenvolver tabelas agregadas, VIEWs e gráficos para responder às seis perguntas de negócio propostas para este projeto avaliativo. Dessa forma, os objetivos do projeto foram alcançados satisfatoriamente, permitindo aplicar, na prática, os conhecimentos de manipulação de dados com Python e SQL obtidos neste curso do SCTEC/SENAI.

