import socket, json

SERVER_IP = "192.168.0.10"   # Cambia por la IP del servidor en tu LAN
SERVER_PORT = 50000

def enviar_recibir(msg):
    with socket.create_connection((SERVER_IP, SERVER_PORT), timeout=5) as s:
        s.sendall((json.dumps(msg, ensure_ascii=False) + "\n").encode("utf-8"))
        buffer = b""
        while b"\n" not in buffer:
            chunk = s.recv(4096)
            if not chunk:
                break
            buffer += chunk
    return json.loads(buffer.decode("utf-8").strip())

def menu():
    print("\n=== Inventario de Laboratorio (Cliente) ===")
    print("1) Registrar equipo")
    print("2) Listar equipos")
    print("3) Buscar por código")
    print("4) Actualizar estado")
    print("0) Salir")

def main():
    while True:
        menu()
        op = input("Opción: ").strip()
        if op == "1":
            codigo = input("Código: ").strip()
            nombre = input("Nombre: ").strip()
            tipo = input("Tipo: ").strip()
            estado = input("Estado (Disponible/En uso): ").strip() or "Disponible"
            resp = enviar_recibir({"accion":"registrar","codigo":codigo,"nombre":nombre,"tipo":tipo,"estado":estado})
            print(resp)
        elif op == "2":
            resp = enviar_recibir({"accion":"listar"})
            if resp.get("resultado") == "ok":
                print("Equipos:")
                for e in resp.get("data", []):
                    print(f"- {e['codigo']} | {e['nombre']} | {e['tipo']} | {e['estado']}")
            else:
                print(resp)
        elif op == "3":
            codigo = input("Código: ").strip()
            resp = enviar_recibir({"accion":"buscar","codigo":codigo})
            print(resp)
        elif op == "4":
            codigo = input("Código: ").strip()
            estado = input("Nuevo estado (Disponible/En uso): ").strip()
            resp = enviar_recibir({"accion":"actualizar","codigo":codigo,"estado":estado})
            print(resp)
        elif op == "0":
            break
        else:
            print("Opción inválida.")

if __name__ == "__main__":
    main()
