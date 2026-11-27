from http.server import SimpleHTTPRequestHandler, HTTPServer
import json, os, subprocess
from agropay_core import AgroPayCore
from puente_sensorial import sincronizar_matriz

db = AgroPayCore()
db.conn.execute("CREATE TABLE IF NOT EXISTS directorio_red (id_usuario TEXT PRIMARY KEY, nombre TEXT, rol TEXT, sector TEXT, telefono TEXT)")
db.conn.execute("CREATE TABLE IF NOT EXISTS certificaciones (id INTEGER PRIMARY KEY AUTOINCREMENT, id_usuario TEXT, nivel TEXT, nota REAL, ts REAL)")
db.conn.commit()

class PuenteHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        limpio = path.split("?").lstrip("/")
        if limpio == "matriz" or limpio.startswith("matriz/"):
            sub = limpio[6:].lstrip("/") or "panel"
            return os.path.join(os.getcwd(), "matriz_sensorial_os", sub)
        if limpio == "admin" or limpio.startswith("admin/"):
            sub = limpio[5:].lstrip("/") or "admin.html"
            return os.path.join(os.getcwd(), "agropay_admin_pro", sub)
        sub = limpio or "index.html"
        return os.path.join(os.getcwd(), "kiosco-pastaza", sub)

    def do_GET(self):
        if self.path == "/api/respaldo_db":
            db.conn.commit()
            data = open("agropay_local.db", "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Disposition", "attachment; filename=agropay_respaldo.db")
            self.end_headers()
            self.wfile.write(data); return
        if self.path == "/api/academia":
            largo = int(self.headers['Content-Length'])
            d = json.loads(self.rfile.read(largo).decode())
            nota = float(d["nota"])
            db.conn.execute("INSERT INTO certificaciones (id_usuario, nivel, nota, ts) VALUES (?, ?, ?, strftime('%s','now'))", (d["id"], d["nivel"], nota))
            if nota >= 8.0:
                db.conn.execute("UPDATE directorio_red SET rol = ? WHERE id_usuario = ?", (d["nivel"], d["id"]))
            db.conn.commit()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(json.dumps({"ok": True, "aprobado": nota >= 8.0}).encode()); return
        if self.path == "/api/ejecutar_matriz":
            out = subprocess.check_output(["sh", "/root/matriz_sensorial_os/ejecutar_ciclo.sh"], stderr=subprocess.STDOUT).decode(errors="ignore")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(json.dumps({"ok": True, "salida": out}).encode()); return
        if self.path == "/api/restaurar_db":
            largo = int(self.headers['Content-Length'])
            binario = self.rfile.read(largo)
            db.conn.close()
            open("agropay_local.db", "wb").write(binario)
            db.__init__("agropay_local.db")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(b'{"ok":true}'); return
        if self.path == "/api/importar_csv":
            largo = int(self.headers['Content-Length'])
            filas = json.loads(self.rfile.read(largo).decode())
            for f in filas:
                if len(f) >= 6 and f.__getitem__(0) != "ID":
                    db.registrar_usuario(f.__getitem__(0), f.__getitem__(1), float(f.__getitem__(5) or 0))
                    db.conn.execute("INSERT OR REPLACE INTO directorio_red VALUES (?, ?, ?, ?, ?)", (f.__getitem__(0), f.__getitem__(1), f.__getitem__(2), f.__getitem__(3), f.__getitem__(4)))
            db.conn.commit()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(b'{"ok":true}'); return
        if self.path == "/api/directorio":
            c = db.conn.cursor()
            c.execute("SELECT d.id_usuario, d.nombre, d.rol, d.sector, d.telefono, IFNULL(u.saldo, 0) FROM directorio_red d LEFT JOIN cuentas u ON d.id_usuario = u.id_usuario")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(json.dumps(c.fetchall()).encode()); return
        if self.path == "/api/estado":
            c = db.conn.cursor()
            c.execute("SELECT id_usuario, nombre, saldo FROM cuentas")
            cuentas = c.fetchall()
            c.execute("SELECT tx_id, origen, destino, monto, estado FROM transacciones ORDER BY timestamp DESC LIMIT 20")
            txs = c.fetchall()
            res = {"cuentas": cuentas, "transacciones": txs, "lora": db.paquete_lora(), "clima": db.paquete_telemetria() + " || " + sincronizar_matriz()}
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(res).encode())
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == "/api/respaldo_db":
            db.conn.commit()
            data = open("agropay_local.db", "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Disposition", "attachment; filename=agropay_respaldo.db")
            self.end_headers()
            self.wfile.write(data); return
        if self.path == "/api/academia":
            largo = int(self.headers['Content-Length'])
            d = json.loads(self.rfile.read(largo).decode())
            nota = float(d["nota"])
            db.conn.execute("INSERT INTO certificaciones (id_usuario, nivel, nota, ts) VALUES (?, ?, ?, strftime('%s','now'))", (d["id"], d["nivel"], nota))
            if nota >= 8.0:
                db.conn.execute("UPDATE directorio_red SET rol = ? WHERE id_usuario = ?", (d["nivel"], d["id"]))
            db.conn.commit()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(json.dumps({"ok": True, "aprobado": nota >= 8.0}).encode()); return
        if self.path == "/api/ejecutar_matriz":
            out = subprocess.check_output(["sh", "/root/matriz_sensorial_os/ejecutar_ciclo.sh"], stderr=subprocess.STDOUT).decode(errors="ignore")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(json.dumps({"ok": True, "salida": out}).encode()); return
        if self.path == "/api/restaurar_db":
            largo = int(self.headers['Content-Length'])
            binario = self.rfile.read(largo)
            db.conn.close()
            open("agropay_local.db", "wb").write(binario)
            db.__init__("agropay_local.db")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(b'{"ok":true}'); return
        if self.path == "/api/importar_csv":
            largo = int(self.headers['Content-Length'])
            filas = json.loads(self.rfile.read(largo).decode())
            for f in filas:
                if len(f) >= 6 and f.__getitem__(0) != "ID":
                    db.registrar_usuario(f.__getitem__(0), f.__getitem__(1), float(f.__getitem__(5) or 0))
                    db.conn.execute("INSERT OR REPLACE INTO directorio_red VALUES (?, ?, ?, ?, ?)", (f.__getitem__(0), f.__getitem__(1), f.__getitem__(2), f.__getitem__(3), f.__getitem__(4)))
            db.conn.commit()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(b'{"ok":true}'); return
        if self.path == "/api/directorio":
            largo = int(self.headers['Content-Length'])
            d = json.loads(self.rfile.read(largo).decode())
            db.registrar_usuario(d["id"], d["nombre"], float(d["saldo"]))
            db.conn.execute("INSERT OR REPLACE INTO directorio_red VALUES (?, ?, ?, ?, ?)", (d["id"], d["nombre"], d["rol"], d["sector"], d["tel"]))
            db.conn.commit()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(b'{"ok":true}'); return
        if self.path == "/api/pagar":
            largo = int(self.headers['Content-Length'])
            d = json.loads(self.rfile.read(largo).decode())
            res = db.pagar_offline(d["de"], d["a"], float(d["monto"]))
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(res).encode())

print("Sistema Unificado: Kiosco en / | Admin en /admin/")
HTTPServer(('0.0.0.0', 8080), PuenteHandler).serve_forever()
