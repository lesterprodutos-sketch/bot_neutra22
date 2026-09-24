import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "promocoes_enviadas.db")

def criar_tabela():
    """ Cria a tabela de histórico se não existir """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS enviadas (
            item_id TEXT PRIMARY KEY,
            data_envio TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def ja_foi_enviado(item_id):
    """ Verifica se o ID do produto já foi enviado nos últimos dias """
    criar_tabela()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM enviadas WHERE item_id = ?", (str(item_id),))
    resultado = cursor.fetchone()
    conn.close()
    return resultado is not None

def registrar_envio(item_id):
    """ Regista o ID do produto enviado """
    criar_tabela()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO enviadas (item_id) VALUES (?)", (str(item_id),))
        conn.commit()
    except sqlite3.IntegrityError:
        pass  # Já existe na base de dados
    finally:
        conn.close()