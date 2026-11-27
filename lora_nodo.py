import time
from agropay_core import AgroPayCore

db = AgroPayCore()
paquete = db.paquete_lora()

if not paquete:
    print("Sin pagos pendientes por transmitir.")
else:
    print("Transmitiendo por enlace LoRa (915 MHz)...")
    print("Payload:", paquete)
    time.sleep(1)
    total = db.procesar_paquete_lora(paquete)
    print(f"Confirmado! {total} transacciones sincronizadas.")
