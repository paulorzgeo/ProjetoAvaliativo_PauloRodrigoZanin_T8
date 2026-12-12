# =================================================================
# Transformar os dados das tabelas Raw e inserir nas tabelas Silver
# =================================================================

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import pandas as pd
from config import DATE_BLOCK_MIN, DATE_BLOCK_MAX
from banco import conectar_bd, executar_sql, inserir_lote

# Configurações

TAMANHO_CHUNK = 100_000
TAMANHO_LOTE_BD = 1_000

COLUNAS_VENDAS = ["date", "date_block_num", "shop_id", "item_id", "item_price", "item_cnt_day"]

# Funções gerais de leitura e limpeza

def ler_tabela_raw(tabela, colunas):
    """Lê uma tabela Raw preservando a ordem original dos registros."""
    conexao = conectar_bd()
    try:
        consulta = (f"SELECT {', '.join(colunas)} "f"FROM {tabela} ORDER BY ctid")
        return pd.read_sql_query(consulta, conexao)
    finally:
        conexao.close()

def limpar_nome(valor):
    """Remove espaços no início/fim e reduz espaços internos repetidos."""
    if pd.isna(valor):
        return ""
    return " ".join(str(valor).split())

def converter_inteiro(serie):
    """Converte uma coluna para inteiro, sinalizando valores inválidos."""
    return pd.to_numeric(serie, errors="coerce").astype("Int64")

def preparar_registros(dataframe, colunas):
    """Converte um DataFrame em lista de tuplas para inserção em lote."""
    return list(dataframe[colunas].itertuples(index=False, name=None))

def inserir_dataframe(tabela, colunas, dataframe):
    """Insere um DataFrame em lotes na tabela informada."""
    if dataframe.empty:
        return 0
    comando = f"""
        INSERT INTO {tabela} ({", ".join(colunas)})
        VALUES ({", ".join(["%s"] * len(colunas))})
    """

    registros = preparar_registros(dataframe, colunas)
    total = 0

    for inicio in range(0, len(registros), TAMANHO_LOTE_BD):
        lote = registros[inicio:inicio + TAMANHO_LOTE_BD]
        total += inserir_lote(comando, lote, tamanho_lote=TAMANHO_LOTE_BD)
    return total

# Transformar categorias de Raw para Silver

def transformar_categorias():
    """
    Limpa e carrega as categorias.
    Deduplicação:
    - Para item_category_id repetido, mantém a primeira ocorrência Raw.
    - Se nomes normalizados se repetirem em IDs diferentes, mantém o
      primeiro ID e cria um mapa dos IDs alternativos para o ID mantido.
    """
    df = ler_tabela_raw("raw_categories", ["item_category_name", "item_category_id"])
    df["item_category_name"] = df["item_category_name"].apply(limpar_nome)
    df["item_category_id"] = converter_inteiro(df["item_category_id"])
    df = df.dropna(subset=["item_category_id"])
    df = df[(df["item_category_name"] != "") & (df["item_category_name"].str.len() <= 255)].copy()
    df["item_category_id"] = df["item_category_id"].astype(int)
    por_id = df.drop_duplicates(subset=["item_category_id"], keep="first").copy()
    categorias = por_id.drop_duplicates(subset=["item_category_name"], keep="first").copy()
    mapa_nome_id = dict(zip(categorias["item_category_name"], categorias["item_category_id"]))
    mapa_categorias = {int(linha.item_category_id): int(mapa_nome_id[linha.item_category_name])
        for linha in por_id.itertuples(index=False)}
    categorias = categorias[["item_category_id", "item_category_name"]]
    total = inserir_dataframe("silver_categories", ["item_category_id", "item_category_name"], categorias)
    print(
        f"silver_categories: {total} registros carregados "
        f"({len(df) - len(categorias)} registros tratados por "
        "duplicidade/validação)."
    )
    return mapa_categorias

# Transforma Lojas de Raw para Silver

def transformar_lojas():
    """
    Limpa e carrega as lojas.
    Deduplicação:
    - Para shop_id repetido, mantém a primeira ocorrência Raw.
    - Para shop_name repetido após limpeza, mantém o primeiro shop_id.
      Os IDs alternativos são mapeados para o ID mantido.
    """
    df = ler_tabela_raw("raw_shops", ["shop_name", "shop_id"])
    df["shop_name"] = df["shop_name"].apply(limpar_nome)
    df["shop_id"] = converter_inteiro(df["shop_id"])
    df = df.dropna(subset=["shop_id"])
    df = df[(df["shop_name"] != "") & (df["shop_name"].str.len() <= 255)].copy()
    df["shop_id"] = df["shop_id"].astype(int)
    por_id = df.drop_duplicates(subset=["shop_id"], keep="first").copy()
    lojas = por_id.drop_duplicates(subset=["shop_name"], keep="first").copy()
    mapa_nome_id = dict(zip(lojas["shop_name"], lojas["shop_id"]))
    mapa_lojas = {int(linha.shop_id): int(mapa_nome_id[linha.shop_name])
        for linha in por_id.itertuples(index=False)}
    lojas = lojas[["shop_id", "shop_name"]]
    total = inserir_dataframe("silver_shops", ["shop_id", "shop_name"], lojas)
    print(
        f"silver_shops: {total} registros carregados "
        f"({len(df) - len(lojas)} registros tratados por "
        "duplicidade/validação)."
    )
    return mapa_lojas

# Transformar Itens de Raw para Silver

def transformar_itens(mapa_categorias):
    """
    Limpa e carrega os itens, respeitando a FK para categorias.
    Deduplicação:
    - Para item_id repetido, mantém a primeira ocorrência Raw.
    - Remove itens sem nome/categoria válida ou cuja categoria não
      exista na Silver; nomes de itens não são UNIQUE no modelo.
    """
    df = ler_tabela_raw("raw_items", ["item_name", "item_id", "item_category_id"])
    df["item_name"] = df["item_name"].apply(limpar_nome)
    df["item_id"] = converter_inteiro(df["item_id"])
    df["item_category_id"] = converter_inteiro(df["item_category_id"])
    df = df.dropna(subset=["item_id", "item_category_id"])
    df = df[(df["item_name"] != "") & (df["item_name"].str.len() <= 255)].copy()
    df["item_id"] = df["item_id"].astype(int)
    df["item_category_id"] = df["item_category_id"].astype(int)
    df = df.drop_duplicates(subset=["item_id"], keep="first").copy()
    df["item_category_id"] = df["item_category_id"].map(mapa_categorias)
    df = df.dropna(subset=["item_category_id"]).copy()
    df["item_category_id"] = df["item_category_id"].astype(int)
    itens = df[["item_id", "item_name", "item_category_id"]]
    total = inserir_dataframe("silver_items", ["item_id", "item_name", "item_category_id"], itens)
    print(f"silver_items: {total} registros carregados.")
    return set(itens["item_id"].astype(int))

# Transformar Vendas de Raw para Silver

def converter_data(data):
    """Converte datas no formato DD.MM.YYYY para objetos date."""
    return pd.to_datetime(data, format="%d.%m.%Y", errors="coerce")

def converter_decimal(valor, casas):
    """Converte valor numérico para Decimal com arredondamento definido."""
    try:
        numero = Decimal(str(valor))
        quantizador = Decimal("1").scaleb(-casas)
        if not numero.is_finite():
            return None
        return numero.quantize(quantizador, rounding=ROUND_HALF_UP)
    except (InvalidOperation, TypeError, ValueError):
        return None

def transformar_vendas(mapa_lojas, ids_itens):
    """
    Converte e carrega as vendas em chunks.
    A chave UNIQUE da Silver é (data_venda, shop_id, item_id).
    Quando houver mais de um registro para essa chave, mantém a primeira
    ocorrência na ordem retornada pela consulta à Raw (ctid).
    Essa regra evita escolher registros aleatoriamente, embora a ordem
    física dos registros possa mudar entre execuções.
    item_cnt_day negativo é mantido, pois representa devolução/ajuste.
    Registros com loja/item inexistente são descartados para respeitar
    as chaves estrangeiras.
    """
    conexao = conectar_bd()
    total_carregado = 0
    total_invalidos = 0
    total_sem_referencia = 0
    total_duplicados = 0
    chaves_processadas = set()
    comando = """
        INSERT INTO silver_sales (data_venda, date_block_num, shop_id, item_id, item_price, item_cnt_day, receita_linha)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    consulta = """
        SELECT
            date,
            date_block_num,
            shop_id,
            item_id,
            item_price,
            item_cnt_day
        FROM raw_sales
        ORDER BY ctid
    """
    try:
        chunks = pd.read_sql_query(consulta, conexao, chunksize=TAMANHO_CHUNK, dtype=str)
        for chunk in chunks:
            chunk["data_venda"] = converter_data(chunk["date"])
            chunk["date_block_num"] = converter_inteiro(chunk["date_block_num"])
            chunk["shop_id"] = converter_inteiro(chunk["shop_id"])
            chunk["item_id"] = converter_inteiro(chunk["item_id"])
            chunk["item_price_num"] = chunk["item_price"].apply(lambda valor: converter_decimal(valor, 2))
            chunk["item_cnt_day_num"] = chunk["item_cnt_day"].apply(lambda valor: converter_decimal(valor, 3))
            valido = (
                chunk["data_venda"].notna()
                & chunk["date_block_num"].between(DATE_BLOCK_MIN, DATE_BLOCK_MAX)
                & chunk["shop_id"].notna()
                & chunk["item_id"].notna()
                & chunk["item_price_num"].notna()
                & chunk["item_cnt_day_num"].notna()
                & (chunk["item_price_num"] >= 0)
            )
            total_invalidos += int((~valido).sum())
            chunk = chunk.loc[valido].copy()
            if chunk.empty:
                continue
            chunk["shop_id"] = chunk["shop_id"].astype(int).map(mapa_lojas)
            chunk["item_id"] = chunk["item_id"].astype(int)
            possui_referencia = (chunk["shop_id"].notna() & chunk["item_id"].isin(ids_itens))
            total_sem_referencia += int((~possui_referencia).sum())
            chunk = chunk.loc[possui_referencia].copy()
            if chunk.empty:
                continue
            chunk["shop_id"] = chunk["shop_id"].astype(int)
            chunk["date_block_num"] = (chunk["date_block_num"].astype(int))
            registros = []
            for linha in chunk.itertuples(index=False):
                chave = (linha.data_venda.date(), int(linha.shop_id), int(linha.item_id))
                preco = linha.item_price_num
                quantidade = linha.item_cnt_day_num
                if preco is None or quantidade is None:
                    total_invalidos += 1
                    continue
                if chave in chaves_processadas:
                    total_duplicados += 1
                    continue
                chaves_processadas.add(chave)
                receita = (preco * quantidade).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                registros.append((chave[0], int(linha.date_block_num), chave[1], chave[2], preco, quantidade, receita))
            for inicio in range(0, len(registros), TAMANHO_LOTE_BD):
                lote = registros[inicio:inicio + TAMANHO_LOTE_BD]
                total_carregado += inserir_lote(comando, lote, tamanho_lote=TAMANHO_LOTE_BD)
            print(
                f"Processado chunk de vendas. "
                f"Total Silver até agora: {total_carregado:,}"
            )
    finally:
        conexao.close()
    print("\nResumo da transformação de vendas:")
    print(f"  Registros carregados: {total_carregado:,}")
    print(f"  Registros inválidos: {total_invalidos:,}")
    print(f"  Sem integridade referencial: {total_sem_referencia:,}")
    print(f"  Duplicados pela chave de negócio: {total_duplicados:,}")
    return total_carregado

# Execução principal

def executar_transformacao():
    """Executa a transformação Raw -> Silver na ordem referencial."""
    try:
        print("Iniciando transformação da camada Raw para Silver...\n")
        executar_sql("""
            TRUNCATE TABLE
                silver_sales,
                silver_items,
                silver_shops,
                silver_categories
            RESTART IDENTITY
        """)
        mapa_categorias = transformar_categorias()
        mapa_lojas = transformar_lojas()
        ids_itens = transformar_itens(mapa_categorias)
        transformar_vendas(mapa_lojas, ids_itens)
        print("\nTransformação e carga da camada Silver concluídas.")
    except Exception as erro:
        print(f"\nErro durante a transformação: {erro}")
        raise

if __name__ == "__main__":
    executar_transformacao()
