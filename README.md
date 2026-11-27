# 🌴 AgroPay & Kiosco Pastaza (Red Rural Offline & LoRa)

Ecosistema financiero, comercial y de telemetría diseñado para operar **100% sin conexión a internet** en comunidades, fincas y comercios de **Puyo y Pastaza, Ecuador**.

## 🚀 Arquitectura del Sistema

* **`agropay_core.py`**: Motor transaccional offline basado en SQLite con firmas SHA-256 y empaquetado de datos ultra ligero para enlaces de radio **LoRa (915 MHz)**.
* **`puente_kiosco.py`**: Servidor web local unificado (puerto `8080`) que conecta las interfaces web con la base de datos local `agropay_local.db`.
* **`kiosco-pastaza/`**: Punto de venta (*Kiosco Sabor Pastaza*) con cobros instantáneos, consulta de saldos y escáner de códigos **QR Offline**.
* **`agropay_admin_pro/`**: Central Ejecutiva única con monitor en vivo de transacciones y paquetes LoRa, vigilancia antifraude, directorio de red (`CLIENTE`, `COLABORADOR`, `CAJA`, `FINCA`), generación de QR individuales, exportación/importación **CSV**, respaldo/restauración **`.db`** y **Academia Técnica** con certificaciones automáticas.
* **`matriz_sensorial_os/` & `puente_sensorial.py`**: Sistema autónomo de reglas ambientales (energía, vigilancia y sensores climáticos) integrado a la telemetría LoRa.

## ⚡ Arranque Rápido en Local (Alpine / iSH / Linux)

```bash
python3 puente_kiosco.py
```

* **Punto de Venta:** `http://127.0.0`
* **Central Ejecutiva Admin Pro:** `http://127.0.0admin/`
* **Portal Academia & Red Comercial:** `http://127.0.0admin/index.html`
* **Panel Matriz Sensorial OS:** `http://127.0.0matriz/`

## 🌐 Demo Web (GitHub Pages)
👉 [Ver Portal en Vivo](https://github.io)
