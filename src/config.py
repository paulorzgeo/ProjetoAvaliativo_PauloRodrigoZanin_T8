#===================================
#Configurações gerais do projeto
#===================================
import os
from pathlib import Path
from dotenv import load_dotenv

# Localização da pasta principal
BASE_DIR = Path(__file__).resolve().parent.parent

# Carregar variáveis do arquivo .env
load_dotenv(BASE_DIR / ".env")

# Configurações para conexão com o PostgreSQL
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# Parâmetros do projeto (12 primeiros blocos mensais)
DATE_BLOCK_MIN = 0
DATE_BLOCK_MAX = 11

# Diretório dos dados brutos
DATA_RAW_DIR = BASE_DIR / "data" / "raw"

# Parâmetros da conexão com banco de dados do PostgreSQL
DB_CONFIG = {
    "host": DB_HOST,
    "port": DB_PORT,
    "database": DB_NAME,
    "user": DB_USER,
    "password": DB_PASSWORD
}

# Verificar se todas as variáveis de conexão foram preenchidas
if not all([DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD]):
    raise ValueError("Verifique as configurações do arquivo .env")
