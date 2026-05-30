import sqlite3
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox as msj
from tkinter import scrolledtext as st

def ventana():
    ventana = tk.Tk()
    ventana.title("Base de Usuarios")
    cuaderno = ttk.Notebook(ventana) 

    pag1 = ttk.Frame(cuaderno)
    cuaderno.add(pag1,text="Agregar")
    label1 = ttk.Label(pag1,text="Agregar un Nuevo Usuario")
    label1.grid(column=0,row=0,padx=5,pady=5)
    usuA = tk.StringVar()
    entry = ttk.Entry(pag1,width=30,textvariable=usuA)
    entry.grid(column=0,row=1,padx=5,pady=5)
    boton = ttk.Button(pag1,text="Agregar",command=lambda: insertar_nuevo_usu(usuA.get()))
    boton.grid(column=0,row=2,padx=5,pady=5)

    pag2 = ttk.Frame(cuaderno)
    cuaderno.add(pag2,text="Buscar")
    label2 = ttk.Label(pag2,text="Buscar Usuario")
    label2.grid(column=0,row=0,padx=5,pady=5)
    usuB = tk.StringVar()
    entry = ttk.Entry(pag2,width=30,textvariable=usuB)
    entry.grid(column=0,row=1,padx=5,pady=5)
    boton = ttk.Button(pag2,text="Buscar",command=lambda: buscar_usu(usuB.get()))
    boton.grid(column=0,row=2,padx=5,pady=5)

    pag3 = ttk.Frame(cuaderno)
    cuaderno.add(pag3,text="Eliminar")
    label3 = ttk.Label(pag3,text="Eliminar Usuario")
    label3.grid(column=0,row=0,padx=5,pady=5)
    usuE = tk.StringVar()
    entry = ttk.Entry(pag3,width=30,textvariable=usuE)
    entry.grid(column=0,row=1,padx=5,pady=5)
    boton = ttk.Button(pag3,text="Eliminar",command=lambda: eliminar_usu(usuE.get()))
    boton.grid(column=0,row=2,padx=5,pady=5)

    pag4 = ttk.Frame(ventana)
    cuaderno.add(pag4,text="Todos")
    label4 = ttk.Label(pag4,text="Listado de Usuarios")
    label4.grid(column=0,row=0,pady=5,padx=5)
    boton = ttk.Button(pag4,text="Listar",command= lambda: listar(scroll))
    boton.grid(column=0,row=1,padx=5,pady=5)
    scroll=st.ScrolledText(pag4, width=30, height=10)
    scroll.grid(column=0,row=2,padx=5,pady=5)
    
    cuaderno.grid(column=0,row=0)
    ventana.mainloop()

def listar(scrolled):
    lis = mostrar_all_usu()
    scrolled.delete("1.0", tk.END)        
    for fila in lis:
        scrolled.insert("1.0",f"{fila}\n\n")
    
def buscar_usu(usu):
    bus, cod = mostrar_usu(usu)

    if cod == 87318:
        msj.showinfo("Busqueda",f"Usuario {bus}, existe en la Base")

    elif cod == 222:
        msj.showinfo("Usuario_error","Usuario no encontrado o no existe en la base")

def conectar():  #Conectamos o Creamos la Base de Datos
    conexion = sqlite3.connect("Usuarios.db")
    try:
        conexion.execute("""
                            create table usuarios(
                            codigo integer primary key autoincrement,
                                usuario text 
                            )
                        """)
        print("Se creo la tabala usuarios")
    except sqlite3.OperationalError:
        print("La tabla usuarios ya existe")
    finally:
        return conexion

def insertar_nuevo_usu(elec): #Agregamos Usuario a la Base
    print("-",elec)
    cone=conectar()
    cursor = cone.cursor()
    cursor.execute("insert into usuarios (usuario) values (?)",(elec,))
    cone.commit()
    msj.showinfo("Agregar",f"El Usuario {elec} ha sido Agregado")
    cone.close()

def mostrar_usu(elec):  #Mostramos Usurio a la Base
    try:
        cone=conectar()
        cursor=cone.cursor()
        cursor.execute("select usuario from usuarios where usuario = ?",(elec,))
        cone.commit()
        usu = cursor.fetchone()  # etchall() -> es para mostrar varios, fetchone()-> es para mostrar un usuario y rowcount -> devuelve 0, si encontro algo, 1, si no encontro nada o elimino nada?
        return usu[0], 87318   #Retornamos Usuario solicitado y codigo de confirmación
    except:
        return None, 222  #Si no se ha encontrado tal usuario retornamos codigo de error
    finally:
        cone.close()

def eliminar_usu(elec):  #Eliminamos Usuario de la Base
    try:
        cone=conectar()
        cursor=cone.cursor()
        cursor=cursor.execute("delete from usuarios where usuario = ?",(elec,))
        usu = cursor.rowcount
        if usu > 0:
            msj.showinfo("Eliminado", f"El usuario '{elec}' ha sido eliminado")
        else:
            msj.showinfo("No encontrado", "Usuario no encontrado")
        cone.commit()
    except:
        msj.showinfo("Error", "Ocurrió un problema al eliminar el usuario")
    finally:
        cone.close()

def mostrar_all_usu():
    try:
        cone=conectar()
        cursor=cone.cursor()
        cursor.execute("select codigo,usuario from usuarios")
        return cursor.fetchall()
    except:
        print("Fallo al mostrar usuarios")
    finally:
        cone.close()

print("Inicio")
if __name__ == "__main__":
    ventana()