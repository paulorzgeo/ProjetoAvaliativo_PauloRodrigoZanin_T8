# =================================================
# Extrair dados do Kaggle e inseri nas tabelas Raw
# =================================================

from pathlib import Path
import kagglehub
import pandas as pd
from config import (DATA_RAW_DIR, DATE_BLOCK_MIN, DATE_BLOCK_MAX)
from banco import executar_sql, inserir_lote

# Configurações

COMPETICAO = "competitive-data-science-predict-future-sales"

TAMANHO_CHUNK = 100_000
TAMANHO_LOTE_BD = 1_000

# Download dos arquivos do Kaggle

def baixar_dados():
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
    try:
        caminho = kagglehub.competition_download(COMPETICAO, output_dir=str(DATA_RAW_DIR))
        print("Download concluído.")
        return Path(caminho)
    except Exception as erro:
        raise RuntimeError(f"Erro ao baixar os dados do Kaggle: {erro}")

# Localizar arquivos CSV

def localizar_arquivo(diretorio, nome_arquivo):
    arquivos = list(diretorio.rglob(nome_arquivo))
    if not arquivos:
        raise FileNotFoundError(f"Arquivo não encontrado: {nome_arquivo}")
    return arquivos[0]

# Preparar registros para inserção

def preparar_registros(dataframe):
    return list(dataframe.itertuples(index=False, name=None))

# Carregar arquivos de dimensão na Raw

def carregar_csv(nome_arquivo, tabela, colunas):
    caminho = localizar_arquivo(DATA_RAW_DIR, nome_arquivo)

    comando = f"""
        INSERT INTO {tabela} ({", ".join(colunas)})
        VALUES ({", ".join(["%s"] * len(colunas))})
    """
    total = 0

    for chunk in pd.read_csv(caminho, dtype=str, keep_default_na=False, chunksize=TAMANHO_CHUNK):
        registros = preparar_registros(chunk[colunas])
        total += inserir_lote(comando, registros, tamanho_lote=TAMANHO_LOTE_BD)
    print(f"{tabela}: {total} registros carregados.")

# Carregar vendas na Raw em chunks

def carregar_vendas():

    caminho = localizar_arquivo(DATA_RAW_DIR, "sales_train.csv")
    colunas = ["date", "date_block_num", "shop_id", "item_id", "item_price", "item_cnt_day"]
    comando = """
        INSERT INTO raw_sales (date, date_block_num, shop_id, item_id, item_price, item_cnt_day)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    total = 0

    for chunk in pd.read_csv(caminho, dtype=str, keep_default_na=False, chunksize=TAMANHO_CHUNK):

        blocos = pd.to_numeric(chunk["date_block_num"], errors="raise")
        chunk = chunk[blocos.between(DATE_BLOCK_MIN, DATE_BLOCK_MAX)]
        
        if chunk.empty:
            continue
        registros = preparar_registros(chunk[colunas])
        total += inserir_lote(comando, registros, tamanho_lote=TAMANHO_LOTE_BD)
    print(f"raw_sales: {total} registros carregados.")

# Executar o processo de extração

def executar_extracao():
    try:
        baixar_dados()
        # Limpar a camada Raw antes de uma nova carga.
        executar_sql("""
            TRUNCATE TABLE
                raw_sales,
                raw_items,
                raw_categories,
                raw_shops
        """)

        # Carregar tabelas de dimensão.
        carregar_csv("items.csv", "raw_items", ["item_name", "item_id", "item_category_id"])
        carregar_csv("item_categories.csv", "raw_categories", ["item_category_name", "item_category_id"])
        carregar_csv("shops.csv", "raw_shops", ["shop_name", "shop_id"])

        # Carregar vendas em chunks.
        carregar_vendas()
        print("\nExtração e carga Raw concluídas com sucesso.")

    except Exception as erro:
        print(f"\nErro durante a extração: {erro}")
        raise

# Ponto de entrada

if __name__ == "__main__":
    executar_extracao()
   