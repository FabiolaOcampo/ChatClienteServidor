import socket  

def iniciar_cliente():
    HOST = "localhost"
    PORT = 5000

    cliente_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        cliente_socket.connect((HOST, PORT))
        print(f"[CLIENTE] Conectado al servidor {HOST}:{PORT}")
        print("[CLIENTE] Escribí tus mensajes. Ingresá 'éxito' para salir.\n")

        while True:
            mensaje = input("Vos: ").strip()

            if mensaje.lower() == "éxito":
                print("[CLIENTE] Cerrando conexión. ¡Hasta luego!")
                break

            if not mensaje:
                print("[CLIENTE] El mensaje no puede estar vacío.")
                continue


            cliente_socket.send(mensaje.encode("utf-8"))

            respuesta = cliente_socket.recv(1024).decode("utf-8")
            print(f"Servidor: {respuesta}\n")

    except ConnectionRefusedError:

        print(f"[ERROR] No se pudo conectar a {HOST}:{PORT}. "
              f"¿El servidor está corriendo?")
    except Exception as e:
        print(f"[ERROR] Problema inesperado: {e}")
    finally:
        cliente_socket.close()
        print("[CLIENTE] Socket cerrado.")

if __name__ == "__main__":
    print("=" * 50)
    print("  CLIENTE DE CHAT - TP Redes 2026")
    print("=" * 50)
    iniciar_cliente()