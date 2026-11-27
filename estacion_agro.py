from agropay_core import AgroPayCore

db = AgroPayCore()

# 1. Simular lectura de sensores (ej. Finca en Puyo)
db.registrar_sensor("finca_puyo_01", 26.5, 84.0, 720.5)

# 2. Simular un pago rural
db.pagar_offline("finca1", "tienda1", 8.0)

# 3. Unir pagos + telemetría en un solo paquete LoRa
pagos = db.paquete_lora()
clima = db.paquete_telemetria()
paquete_total = "||".join(filter(None, [pagos, clima]))

print("--- PAQUETE HÍBRIDO LORA LISTO ---")
print(paquete_total)
