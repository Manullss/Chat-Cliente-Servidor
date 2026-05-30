import tkinter as tk 
from tkinter import ttk
from tkinter import scrolledtext as st 
from tkinter import messagebox as msj  #Nos arroja mensajes por si algo fallo o si el usuario es incorrecto
import socket   #Establece conexiones locales o remotas
import threading   #Ejecuta funciones al mismo tiempo
import json
import queue   #Cola para guardar mensajes recibidos

SERVER = "127.0.0.1"  #Colocamos la Ip del Servidor
PORT = 5000 

cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)     #Creamos el Cliente  |socket.AF_INET - usamos IPv4|  socket.SOCK_STREAM - Usamos TCP
cliente.connect((SERVER, PORT))  
cliente.settimeout(0.7)     #En el hilo recibir() ara que recv() no se quede congelado cuando cambiamos de modo de chat. Si no llega nada en 0.5 segundos, pasa al except

cola = queue.Queue()

usu = None          #Lista de usuarios en linea que nos envia el servidor
passe = True        #Bandera que nos indica si continuamos en el programa o no
ventana = None      #Nos indica la ventana actual
conexion_establecida = False    #Bandera que nos indica si continuamos en algun modo de chat o no  
after_id = None     #Le indica al after que hemos cerrado el modo de chat y por lo cual finalice el after actual

datos = []      #Guarda información como nuestro_nombre, nombre_destino, modo de chat que hemos escogido

def ventana1_usuario():     #Ventana 1
    global ventana1, usuario

    ventana1 = tk.Tk()
    ventana1.geometry("200x120")
    ventana1.title("Ingresar Usuario")

    label = ttk.Label(ventana1,text="Ingrese Usuario",font=("Arial",16))
    label.grid(column=0,row=2,padx=5,pady=7)

    usuario = tk.StringVar()
    entry = ttk.Entry(ventana1,width=30,textvariable=usuario)
    entry.grid(column=0,row=3,padx=7,pady=8)

    boton = ttk.Button(ventana1,text="Enviar",command=lambda: respuesta_server(usuario.get(), "vent_1", None))
    boton.grid(column=0,row=4,padx=5,pady=5)

    ventana1.protocol("WM_DELETE_WINDOW", lambda: al_cerrar("vent_1"))
    ventana1.mainloop() 

def ventana2_chat_priv_0_publ():    #Ventana 2
    global ventana2
    
    ventana2=tk.Tk()
    ventana2.title("elección...")
    ventana2.geometry("240x200")
    Labelframe1=ttk.LabelFrame(ventana2,text="- 1 -",labelanchor="n")
    Labelframe1.place(x=20,y=90,height=80,width=200,anchor="sw")

    Labelframe2=ttk.LabelFrame(ventana2,text="- 2 -",labelanchor="n")
    Labelframe2.place(x=20,y=180,height=80,width=200,anchor="sw")

    boton1=ttk.Button(Labelframe1,text="Chat Privado",command=lambda: respuesta_server("elec_1","vent_2",None))
    boton1.pack(side=tk.TOP,fill=tk.BOTH,ipadx=20,ipady=15,pady=5)
    boton2=ttk.Button(Labelframe2,text="Chat Publico",command=lambda: respuesta_server("elec_2", "vent_2", datos[0]))
    boton2.pack(side=tk.TOP,fill=tk.BOTH,ipadx=20,ipady=15,pady=5)

    ventana2.protocol("WM_DELETE_WINDOW", lambda: al_cerrar("vent_2"))  #Al precionar la x de la ventana, automaticamente salta a la función al_cerrar
    ventana2.mainloop()

def chat_pri_enlinea(lista_usu):    #Ventana 3
    global ventana3

    ventana3=tk.Tk()
    ventana3.title("En línea")
    ventana3.geometry("330x250")
    label1=ttk.Label(ventana3,text="Usuarios en Línea",font=("Arial",12))
    label1.grid(column=0,row=0,pady=5)
    
    boton2 = ttk.Button(ventana3,text="Refresh",command= lambda: respuesta_server("refresh","refresh",None))
    boton2.grid(column=1,row=0,pady=10,ipady=10,sticky="w")

    labelframe1=ttk.Labelframe(ventana3,text="En línea",labelanchor="n")
    labelframe1.grid(column=0,row=1,padx=17,pady=5,sticky="we")
    
    lis=[]

    for i in range(len(lista_usu)):  #Muestra usuarios en Linea vertical
        labelusuario=ttk.Label(labelframe1,text=f"{i+1} - {lista_usu[i]}", font=("Calibri",16))
        labelusuario.grid(column=0,row=i,padx=5,pady=5,sticky="W")
        botonusuario=ttk.Button(labelframe1,text="Chat",command=lambda i=i : respuesta_server(f"{lista_usu[i]}", "vent_3", datos[0])) #datos[0] ->nombre de cliente, i=i  funciona por que esto congela el valor actual del loop en ese momento  boton1 -> guarda1 , boton2 -> guarda2
        botonusuario.grid(column=1,row=i,padx=15,pady=5)
        lis.append(botonusuario) 

    ventana3.protocol("WM_DELETE_WINDOW", lambda: al_cerrar("vent_3"))
    ventana3.mainloop()

def ventana_chat():     #Ventana 4
    global ventana4, scroltext1, after_id

    ventana4=tk.Tk()
    ventana4.title("Chat")
    ventana4.geometry("408x355")

    scroltext1=st.ScrolledText(ventana4,width=47,heigh=13)
    scroltext1.grid(column=0,row=0,pady=10)

    labelframe=ttk.LabelFrame(ventana4)
    labelframe.grid(column=0,row=1, sticky="we")

    scroltext2=st.ScrolledText(labelframe,width=35,heigh=5)
    scroltext2.grid(column=0,row=0,sticky="w",padx=5)

    hilo = threading.Thread(target=recibir, daemon=True)
    hilo.start()
    
    botonEnv=ttk.Button(labelframe,text="Enviar",command=lambda: enviar(scroltext2.get(1.0,tk.END)))
    botonEnv.grid(column=1,row=0,sticky="e",ipady=13,ipadx=7)

    after_id = ventana4.after(1000, revisar_cola)  #revisamos la funcion revisar_cola cada 1 segundo para ver si hay mensajes nuevos
    ventana4.protocol("WM_DELETE_WINDOW", lambda: al_cerrar("vent_4"))
    ventana4.mainloop()


def respuesta_server(u, vent, otros):    #Toda esta función es el proceso para establecer una conexión con tal o tales personas
    global conexion_establecida     #Traemos la variable global, cuando cambia de False a True
    global ventana      #Seguimos a la siguiente ventana
    global usu      #Traemos la lista de usuarios online

    datos_env = {"dato": u, 
                 "ventana": vent, 
                 "otros": otros
                }
    try:
        cliente.send(json.dumps(datos_env).encode())       #Enviamos al server
        resp = json.loads(cliente.recv(1024).decode())     #Recibimos del server
 
        if vent == "vent_1":

            if resp["respuesta"] == 87318:
                datos.append(u)         #Agregamos a la lista datos el nombre
                ventana = "vent_2"      #Pasamos a ventana2
                ventana1.destroy()      #Cerramos la primera ventana
        
            elif resp["respuesta"] == 222:
                usuario.set("")     #Borramos lo escrito en la primera ventana
                msj.showinfo("Error","Usuario Invalido")

        elif vent == "vent_2":     #Ventana 2 eleccion de chat privado o publico

            if resp["respuesta"] == "Confir_1_pri":     #chat privado
                usu = resp["lista"]    #pasamos la lista usuarios online a la varible global para pasarla a chat_pri
                ventana = "vent_3"  #pasamos a ventana 3
                ventana2.destroy()

            elif resp["respuesta"] == "Confir_2_publ":      #chat publico
                datos.append("Todos")  #Si escogemos chat publico guardamos en dato, (todos y el modo escogido, osea publico)
                datos.append("Vent_4_Publ")
                conexion_establecida = True
                ventana = "vent_4"
                ventana2.destroy()
                
        elif vent == "vent_3":  #Ventana 3 chat privado, lista de usuarios a escoger

            if resp["respuesta"] == "Aceptar_Conexion":
                datos.append(u)     #guardamos el nombre de la persona con la que queremos establecer conexión y modo escogido osea privado
                datos.append("Vent_4_Pri")
                conexion_establecida = True
                ventana = "vent_4"
                ventana3.destroy()

            elif resp["respuesta"] == "refresh":
                ventana = "vent_3" #continuamos en la misma ventana 
                usu = resp["lista"]

            elif resp["respuesta"] == "Error":
                ventana = "vent_3" 
                usu = resp["lista"]
    except:
        msj.showinfo("Error Server","Ocurrio un error en el servidor")

def al_cerrar(v):  #Función que segun la ventana en la que estemos ara cierto procedimiento para eliminar y cerrar el programa
    global passe, ventana, conexion_establecida, after_id

    if v == "vent_1":
        passe = False
        cliente.close()
        ventana1.destroy()

    elif v == "vent_2":
        try:
            cliente.close()                 
            passe = False                   #finalizamos el siclo while
            mj = {"salir": "salir", "nombre": datos[0]}
            cliente.send(json.dumps(mj).encode())    #Modificar para que se envie en archivo jason                    
        except:
            pass           #por ultimo cerramos la ventana
        ventana2.destroy() 

    elif v == "vent_3":
        ventana = "vent_2"
        ventana3.destroy()

    elif v == "vent_4":
        if after_id:  #Cancelar el after()
            ventana4.after_cancel(after_id)

        opc = msj.askyesno("¿salir o continuar?","¿Desea Continuar con otro modo de chat?")
        if opc == True:                     #Continuar
            mj = {"continuar": "continuar","nombre": datos[0]}
            cliente.send(json.dumps(mj).encode())
            datos.pop(2)
            datos.pop(1)
            ventana = "vent_2"
            conexion_establecida = False
            ventana4.destroy()    
        else:
            mj = {"salir": "salir","nombre": datos[0]}         #Salir
            cliente.send(json.dumps(mj).encode())    
            cliente.close()                 
            passe = False   
            conexion_establecida = False
            ventana4.destroy()    
         
 
#Una vez establecida la conexion, Conexion_establecida = True, salimos de la función respuesta server() y continuamos a ventana 4 
def revisar_cola():
    global after_id
    try:
        if not cola.empty():   #si la cola no esta vacia, insertamos el mensaje en scroltext1
            mensaje = cola.get()
            scroltext1.insert(tk.END, mensaje + "\n")
        after_id = ventana4.after(1000, revisar_cola)    #Volvemos a revisar esta misma función dentro de 1 segundo
    except:
        pass  #Si ventana4 fue destruida, detenemos

def recibir():    #Recibimos mensajes del server 
    while conexion_establecida == True:
        try:
            resp = json.loads(cliente.recv(1024).decode())   #Recibimos mensaje asta 1024 bytes

            mj = resp["msj"]   #mensaje de con quien hemos conectado
            nom = resp["nombre"]  #nombre de quien lo envio
            mensaje = f"{nom} - {mj}"
            cola.put(mensaje)   #añadimos a la cola un string
        except:
            pass
    #----------------------

def enviar(msj):    #Enviamos mensaje al server
    d={
    "nombre": datos[0],
    "destino": datos[1],
    "modo": datos[2],
    "ventana": "vent_4",
    "msj": msj
    }

    mj = json.dumps(d)     #Creamos el mensaje en formato json
    cliente.send(mj.encode())   #Enviamos el mensaje codificado

#----Inicio-----
ventana1_usuario()  #una vez que salga de respuesta_server y conexion cambie a true, no creo que automaticamente salte ventana 4 ya que las demas funciones anteriores no se cerrarian, quedando en ventana1 siempre, con lo cual no pasa al siguiente paso que son los hilos
while passe == True:
    if ventana == "vent_2": 
        ventana2_chat_priv_0_publ() 
    if ventana == "vent_3": 
        u = usu  #pasasmos la lista de usuarios online
        chat_pri_enlinea(u)
    if ventana == "vent_4" and conexion_establecida == True:
        ventana_chat()
    else:
        msj.showinfo("Fin","La Conexión ha finalizado")
try:
    cliente.close()        
except:
    pass




