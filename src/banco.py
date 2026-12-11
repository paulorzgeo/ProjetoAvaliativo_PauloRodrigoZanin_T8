#===================================
# Funções de conexão com PostgreSQL
#===================================

import psycopg2
from psycopg2.extras import execute_batch
from config import DB_CONFIG

# Estabelecer conexão com PostgreSQL

def conectar_bd():
    try:
        conexao = psycopg2.connect(**DB_CONFIG)
        return conexao
    except psycopg2.Error as erro:
        raise RuntimeError(f"Erro ao conectar com o PostgreSQL: {erro}")

# Executar comandos SQL

def executar_sql(comando, parametros=None, retornar_resultado=False):
    conexao = conectar_bd()
    try:
        with conexao.cursor() as cursor:
            cursor.execute(comando, parametros)
            if retornar_resultado:
                resultado = cursor.fetchall()
            else:
                resultado = cursor.rowcount
        conexao.commit()
        return resultado
    except psycopg2.Error as erro:
        conexao.rollback()
        raise RuntimeError(f"Erro ao executar comando SQL: {erro}")
    finally:
        conexao.close()

# Inserir dados em lotes

def inserir_lote(comando, dados, tamanho_lote=1000):
    if not dados:
        return 0
    conexao = conectar_bd()
    try:
        with conexao.cursor() as cursor:
            execute_batch(cursor, comando, dados, page_size=tamanho_lote)
        conexao.commit()
        return len(dados)
    except psycopg2.Error as erro:
        conexao.rollback()
        raise RuntimeError(f"Erro ao inserir dados em lote: {erro}")
    finally:
        conexao.close()
