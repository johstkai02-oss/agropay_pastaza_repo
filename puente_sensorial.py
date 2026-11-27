import os, sqlite3, time
from agropay_core import AgroPayCore

db = AgroPayCore()
carpeta = "/root/matriz_sensorial_os"

def sincronizar_matriz():
    sens = open(f"{carpeta}/sensores").read().strip() if os.path.exists(f"{carpeta}/sensores") else ""
    bit = open(f"{carpeta}/bitacora").read().strip().splitlines() if os.path.exists(f"{carpeta}/bitacora") else []
    ultimo_evento = bit.pop() if bit else "SIN_EVENTOS"
    db.conn.execute("CREATE TABLE IF NOT EXISTS matriz_eventos (id INTEGER PRIMARY KEY AUTOINCREMENT, datos TEXT, evento TEXT, ts REAL, estado TEXT)")
    db.conn.execute("INSERT INTO matriz_eventos (datos, evento, ts, estado) VALUES (?, ?, ?, 'PENDIENTE')", (sens, ultimo_evento, time.time()))
    db.conn.commit()
    return f"MTZ|{ultimo_evento[:35]}"

if __name__ == "__main__":
    print("Paquete Matriz -> LoRa:", sincronizar_matriz())
