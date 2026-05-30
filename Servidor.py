import socket
import threading
import usuarios  
import json

HOST = "127.0.0.1"    #Ip del servidor
PORT = 5000

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

#Estructuras Globales
clientes = {}      #Guarda datos como {"Nombre":[socket, modo_de_chat]}
usuarios_online = []   #Gaurda nombres de usuarios conectados actualmente en el servidor
clie = []       #Gaurda sockets de los clientes

lock = threading.Lock()  #Para que varios hilos de clientes no soliciten o cambien datos globales al mismo tiempo y alla erroes, usamos threading.Lock()

def recibir_mensaje(cliente):                          #Función para recibir json
    datos = json.loads(cliente.recv(1024).decode())
    if not datos:
        return None
    return datos

def manejar_cliente(cliente):    #Proceso de peticiones y guardado de datos de clientes
    nombre = None
    print("Inicio de manejar_cliente")
    while True:
        try:
            mensaje = recibir_mensaje(cliente)

            if mensaje.get("ventana") == "vent_1":          #---Ventana 1---
                nombre = mensaje["dato"]
                _, res = usuarios.mostrar_usu(nombre)

                resp1 = {"respuesta": res}
                cliente.send(json.dumps(resp1).encode())

                if res == 87318:
                    with lock:     #Con With lock hacemos que cierto hilo use tal recurso global y con lo cual los demas hilos tendran que esperar para usar ese recurso asta que sea desocupado por el hilo que lo solicito primero
                        if nombre not in usuarios_online:
                            usuarios_online.append(nombre)
                            clie.append(cliente)
                            clientes[nombre] = {"socket": cliente, "modo": None}
                print("Fin de proceso 1")

            elif mensaje.get("ventana") == "vent_2":        #---Ventana 2---
                if mensaje["dato"] == "elec_1":                        #Elección chat privado
                    resp2 = { "respuesta": "Confir_1_pri", "lista": usuarios_online}
                    cliente.send(json.dumps(resp2).encode())

                elif mensaje["dato"] == "elec_2":                      #Elección chat publico
                    with lock:
                        if mensaje["otros"] in clientes:              
                            clientes[mensaje["otros"]]["modo"] = "Vent_4_Publ"

                    resp2 = {"respuesta": "Confir_2_publ"}
                    cliente.send(json.dumps(resp2).encode())
                print("Fin de proceso 2")

            elif mensaje.get("ventana") == "refresh":       #---Refresh---
                respR = {"respuesta": "refresh","lista": usuarios_online}
                cliente.send(json.dumps(respR).encode())

            elif mensaje.get("ventana") == "vent_3":        #---Ventana 3---
                destino = mensaje["dato"]

                with lock:
                    if destino in usuarios_online:
                        resp3 = {"respuesta": "Aceptar_Conexion"}
                        cliente.send(json.dumps(resp3).encode())

                        if mensaje["otros"] in clientes:
                            clientes[mensaje["otros"]]["modo"] = "Vent_4_Pri"
                    else:
                        resp3 = {"respuesta": "Error", "lista": usuarios_online}
                        cliente.send(json.dumps(resp3).encode())

                print("Fin de proceso 3")

            elif mensaje.get("ventana") == "vent_4":        #---Ventana 4---
                if mensaje["modo"] == "Vent_4_Pri":      #Chat Privado
                    try:
                        destino = mensaje["destino"]

                        with lock:
                            if destino in clientes:
                                if clientes[destino]["modo"] == "Vent_4_Pri":
                                    clieRev = clientes[destino]["socket"]
                                    clieRev.send(json.dumps(mensaje).encode())
                            else:
                                menError = { "nombre": destino, "mensaje": "Error - Usuario fuera de línea"}
                                cliente.send(json.dumps(menError).encode())
                    except Exception as e:
                        print("Error chat privado:", e)

                elif mensaje["modo"] == "Vent_4_Publ":   #Chat Publico
                    with lock:
                        for nombre in clientes:
                            try:
                                datos_cliente = clientes[nombre]
                                if (datos_cliente["socket"] != cliente and datos_cliente["modo"] == "Vent_4_Publ"):
                                    cli = datos_cliente["socket"]
                                    cli.send(json.dumps(mensaje).encode())
                            except Exception as e:
                                print("Error enviando público:", e)
                print("Fin de proceso 4")

            elif mensaje.get("continuar") == "continuar":       #---Continuar---    
                nombre = mensaje["nombre"]

                with lock:
                    if nombre in clientes:
                        clientes[nombre]["modo"] = None

            elif mensaje.get("salir") == "salir":               #---Salir---
                try:
                    nombre = mensaje["nombre"]
                    with lock:
                        if cliente in clie:
                            clie.remove(cliente)   #Quita el socket de tal cliente de la lista clie
                        if nombre in usuarios_online:  #Quita el nombre de tal usuario de la lista usuarios_online
                            usuarios_online.remove(nombre)
                        if nombre in clientes:   #Quita el cliente del diccionario clientes
                            del clientes[nombre]
                    print(f"{nombre} salió del chat")
                except Exception as e:
                    print("Error de eliminación:", e)
                break  #Rompemos el siclo while
            print("Fin de bucle de conexión")

        except Exception as e:      #Hubo algun error en el server o la conexión con el cliente, pues eliminamos datos del cliente y cerramos el hilo
            print("Error en manejar_cliente:", e)
            try:            #Limpieza automatica si el cliente se desconecta
                with lock:
                    if cliente in clie:
                        clie.remove(cliente)
                    if nombre in usuarios_online:
                        usuarios_online.remove(nombre)
                    if nombre in clientes:
                        del clientes[nombre]
            except:
                pass
            break
    cliente.close()
    print("Hilo finalizado")

print("Servidor de chat iniciado...")

while True:
    cliente, direccion = server.accept()    #Recibimos la conexión entrante del cliente
    print(f"Conectado desde {direccion}")

    hilo = threading.Thread(target=manejar_cliente, args=(cliente,))    #Creamos un hilo para el cliente
    hilo.start()

    print("Fin")