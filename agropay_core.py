import sqlite3
import hashlib
import time

class AgroPayCore:
    def __init__(self, db_name="agropay_local.db"):
        self.conn = sqlite3.connect(db_name)
        c = self.conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS cuentas (id_usuario TEXT PRIMARY KEY, nombre TEXT, saldo REAL DEFAULT 0.0)")
        c.execute("CREATE TABLE IF NOT EXISTS transacciones (tx_id TEXT PRIMARY KEY, origen TEXT, destino TEXT, monto REAL, timestamp REAL, estado TEXT DEFAULT 'PENDIENTE')")
        c.execute("CREATE TABLE IF NOT EXISTS telemetria (id INTEGER PRIMARY KEY AUTOINCREMENT, nodo TEXT, temp REAL, hum REAL, luz REAL, ts REAL, estado TEXT)")
        self.conn.commit()

    def registrar_usuario(self, id_usuario, nombre, saldo_inicial=0.0):
        c = self.conn.cursor()
        c.execute("INSERT OR IGNORE INTO cuentas VALUES (?, ?, ?)", (id_usuario, nombre, saldo_inicial))
        self.conn.commit()

    def pagar_offline(self, origen, destino, monto):
        c = self.conn.cursor()
        c.execute("SELECT saldo FROM cuentas WHERE id_usuario = ?", (origen,))
        fila = c.fetchone()
        if not fila or fila.__getitem__(0) < monto:
            return {"ok": False, "error": "Sin saldo"}
        ts = time.time()
        tx_id = hashlib.sha256(f"{origen}:{destino}:{monto}:{ts}".encode()).hexdigest()[:10]
        c.execute("UPDATE cuentas SET saldo = saldo - ? WHERE id_usuario = ?", (monto, origen))
        c.execute("UPDATE cuentas SET saldo = saldo + ? WHERE id_usuario = ?", (monto, destino))
        c.execute("INSERT INTO transacciones VALUES (?, ?, ?, ?, ?, 'PENDIENTE')", (tx_id, origen, destino, monto, ts))
        self.conn.commit()
        return {"ok": True, "tx_id": tx_id}

    def paquete_lora(self):
        c = self.conn.cursor()
        c.execute("SELECT tx_id, origen, destino, monto FROM transacciones WHERE estado='PENDIENTE'")
        return ";".join([f"{r[0]}|{r[1]}>{r[2]}:{r[3]}" for r in c.fetchall()])

    def procesar_paquete_lora(self, paquete_str):
        if not paquete_str.strip(): return 0
        c = self.conn.cursor()
        for item in paquete_str.split(";"):
            tx_id = item.split("|")[0]
            c.execute("UPDATE transacciones SET estado='SINCRONIZADO' WHERE tx_id=?", (tx_id,))
        self.conn.commit()
        return len(paquete_str.split(";"))

    def registrar_sensor(self, nodo, temp, humedad, luz):
        c = self.conn.cursor()
        c.execute("INSERT INTO telemetria (nodo, temp, hum, luz, ts, estado) VALUES (?, ?, ?, ?, ?, 'PENDIENTE')", (nodo, temp, humedad, luz, time.time()))
        self.conn.commit()

    def paquete_telemetria(self):
        c = self.conn.cursor()
        c.execute("SELECT nodo, temp, hum, luz FROM telemetria WHERE estado='PENDIENTE'")
        return ";".join([f"TEL|{r[0]}|T:{r[1]}|H:{r[2]}|L:{r[3]}" for r in c.fetchall()])
