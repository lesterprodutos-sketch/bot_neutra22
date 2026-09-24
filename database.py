import sqlite3

DB_NAME = "promocoes_enviadas.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ofertas (
            id TEXT PRIMARY KEY,
            titulo TEXT,
            preco REAL,
            data_envio TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def oferta_ja_enviada(item_id: str) -> bool:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM ofertas WHERE id = ?", (item_id,))
    resultado = cursor.fetchone()
    conn.close()
    return resultado is not None

def registrar_oferta(item_id: str, titulo: str, preco: float):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO ofertas (id, titulo, preco) VALUES (?, ?, ?)", (item_id, titulo, preco))
    conn.commit()
    conn.close()