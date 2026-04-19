import socket       
import sqlite3      
import datetime     
import threading

def inicializar_db():
    try:
        conexion = sqlite3.connect("mensajes.db")
        cursor = conexion.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mensajes (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                contenido   TEXT    NOT NULL,
                fecha_envio TEXT    NOT NULL,
                ip_cliente  TEXT    NOT NULL
            )
        """)

        conexion.commit()
        conexion.close()
        print("[DB] Base de datos inicializada correctamente.")
    except sqlite3.Error as e:
        print(f"[ERROR DB] No se pudo inicializar la base de datos: {e}")
        raise  

def guardar_mensaje(contenido, ip_cliente):
    try:
        conexion = sqlite3.connect("mensajes.db")
        cursor = conexion.cursor()

        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("""
            INSERT INTO mensajes (contenido, fecha_envio, ip_cliente)
            VALUES (?, ?, ?)
        """, (contenido, timestamp, ip_cliente))

        conexion.commit()
        conexion.close()

        print(f"[DB] Mensaje guardado | IP: {ip_cliente} | Fecha: {timestamp}")
        return timestamp  

    except sqlite3.Error as e:
        print(f"[ERROR DB] No se pudo guardar el mensaje: {e}")
        return None

def manejar_cliente(conexion_cliente, direccion_cliente):
    ip_cliente = direccion_cliente[0]
    print(f"[SERVIDOR] Cliente conectado desde {ip_cliente}")

    try:
        while True:
            datos = conexion_cliente.recv(1024)

            if not datos:
                print(f"[SERVIDOR] Cliente {ip_cliente} desconectado.")
                break

            mensaje = datos.decode("utf-8").strip()
            print(f"[RECIBIDO] De {ip_cliente}: {mensaje}")

            timestamp = guardar_mensaje(mensaje, ip_cliente)

            if timestamp:
                respuesta = f"Mensaje recibido: {timestamp}"
            else:
                respuesta = "Error: no se pudo guardar el mensaje."

            conexion_cliente.send(respuesta.encode("utf-8"))

    except ConnectionResetError:
        print(f"[SERVIDOR] Conexión con {ip_cliente} interrumpida.")
    except Exception as e:
        print(f"[ERROR] Problema con el cliente {ip_cliente}: {e}")
    finally:
        conexion_cliente.close()


def inicializar_socket():
   
    servidor_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    servidor_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    return servidor_socket


def aceptar_conexiones(servidor_socket):
    HOST = "localhost"
    PORT = 5000

    try:
        servidor_socket.bind((HOST, PORT))
        servidor_socket.listen(5)
        print(f"[SERVIDOR] Escuchando en {HOST}:{PORT} ...")

        while True:
            conexion_cliente, direccion = servidor_socket.accept()

            hilo = threading.Thread(
                target=manejar_cliente,
                args=(conexion_cliente, direccion)
            )
            hilo.daemon = True 
            hilo.start()

    except OSError as e:
        if e.errno == 98 or e.errno == 10048: 
            print(f"[ERROR] El puerto {PORT} ya está en uso. "
                  f"Cerrá el proceso que lo ocupa y volvé a intentar.")
        else:
            print(f"[ERROR] No se pudo iniciar el servidor: {e}")
    except KeyboardInterrupt:
        print("\n[SERVIDOR] Servidor detenido por el usuario.")
    finally:
        servidor_socket.close()
        print("[SERVIDOR] Socket cerrado.")


if __name__ == "__main__":
    print("=" * 50)
    print("  SERVIDOR DE CHAT - TP Redes 2026")
    print("=" * 50)

    inicializar_db()
    srv = inicializar_socket()
    aceptar_conexiones(srv)