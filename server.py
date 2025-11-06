import socket
import threading
import json
import os

HOST = "0.0.0.0"      
PORT = 50000
FILE_DB = "inventario.json"

lock = threading.Lock()  # Para evitar conflictos al escribir el archivo

# ================== Persistencia ==================
def cargar_inventario():
    if not os.path.exists(FILE_DB):
        return []
    with open(FILE_DB, "r", encoding="utf-8") as f:
        return json.load(f)

def guardar_inventario(data):
    with open(FILE_DB, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ================== Lógica de negocio ==================
def procesar_mensaje(msg):
    accion = msg.get("accion")
    inventario = cargar_inventario()

    if accion == "registrar":
        nuevo = {
            "codigo": msg.get("codigo"),
            "nombre": msg.get("nombre"),
            "tipo": msg.get("tipo"),
            "estado": msg.get("estado", "Disponible")
        }
        # Validar duplicado
        if any(e["codigo"] == nuevo["codigo"] for e in inventario):
            return {"resultado": "error", "mensaje": "El código ya existe"}

        inventario.append(nuevo)
        with lock:
            guardar_inventario(inventario)

        return {"resultado": "ok", "mensaje": "Equipo registrado"}

    elif accion == "listar":
        return {"resultado": "ok", "data": inventario}

    elif accion == "buscar":
        codigo = msg.get("codigo")
        encontrado = next((e for e in inventario if e["codigo"] == codigo), None)
        if encontrado:
            return {"resultado": "ok", "data": encontrado}
        return {"resultado": "error", "mensaje": "Equipo no encontrado"}

    elif accion == "actualizar":
        codigo = msg.get("codigo")
        estado = msg.get("estado")
        for e in inventario:
            if e["codigo"] == codigo:
                e["estado"] = estado
                with lock:
                    guardar_inventario(inventario)
                return {"resultado": "ok", "mensaje": "Estado actualizado"}
        return {"resultado": "error", "mensaje": "Código no existe"}

    return {"resultado": "error", "mensaje": "Acción no válida"}

# ================== Manejo por cliente ==================
def atender_cliente(conn, addr):
    print(f"[+] Cliente conectado: {addr}")
    try:
        buffer = b""
        while True:
            data = conn.recv(4096)
            if not data:
                break
            buffer += data
            if b"\n" in buffer:
                raw = buffer.decode("utf-8").strip()
                buffer = b""
                msg = json.loads(raw)
                resp = procesar_mensaje(msg)
                conn.sendall((json.dumps(resp, ensure_ascii=False) + "\n").encode("utf-8"))
    except:
        print(f"[!] Error con cliente {addr}")
    finally:
        conn.close()
        print(f"[-] Cliente desconectado: {addr}")

# ================== Servidor principal ==================
def main():
    print(f"Servidor iniciado en {HOST}:{PORT}")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, PORT))
        server.listen()
        print("📡 Esperando clientes...")

        while True:
            conn, addr = server.accept()
            hilo = threading.Thread(target=atender_cliente, args=(conn, addr), daemon=True)
            hilo.start()

if __name__ == "__main__":
    main()
