# :computer: Chat-Cliente-Servidor &nbsp; &nbsp; &nbsp; 	[![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=fff)](#) [![GitHub Copilot](https://img.shields.io/badge/GitHub%20Copilot-000?logo=githubcopilot&logoColor=fff)](#) [![SQLite](https://img.shields.io/badge/SQLite-%2307405e.svg?logo=sqlite&logoColor=white)](#)

## Chat Multicliente TCP/IP
Un sistema de chat en tiempo real basado en Python que permite la comunicación entre múltiples clientes a través de una arquitectura cliente-servidor TCP/IP, con soporte para chats privados y públicos.

<img width="968" height="302" alt="Cliente_sser" src="https://github.com/user-attachments/assets/98ea9bdc-73e7-4ea9-9bbf-7fcabd71e6db" />

## :clipboard: Descripción del Proyecto
Este proyecto implementa una aplicación de chat completa que incluye:

- **Servidor de Chat** (`servidor.py`): Gestor central de conexiones y mensajes
- **Cliente Gráfico** (`Cliente_chat.py`): Interfaz de usuario con Tkinter
- **Gestor de Usuarios** (`usuarios.py`): Sistema de registro y administración de usuarios en SQLite

## 🏗️ Arquitectura
<img width="786" height="659" alt="Esquema_chat" src="https://github.com/user-attachments/assets/8f95d4a3-1fc7-49a1-a0bc-849c7734be09" />

## 📁 Archivos del Proyecto

### 1. **Cliente_chat.py** - Cliente Gráfico :bust_in_silhouette:
Cliente Tkinter que proporciona la interfaz de usuario para:
- Login de usuario
- Selección de modo de chat (Privado/Público)
- Lista de usuarios en línea
- Ventana de chat con scroll
- Gestión de conexiones y mensajería en tiempo real

**Características:**
- Interfaz intuitiva con múltiples ventanas
- Threading para recepción de mensajes sin bloquear la UI
- Cola de mensajes para sincronización
- Manejo de conexión/desconexión

### 2. **servidor.py** - Servidor Central :mailbox_with_no_mail:
Servidor TCP que gestiona:
- Aceptación de múltiples conexiones simultáneas
- Autenticación de usuarios
- Enrutamiento de mensajes privados
- Broadcast de mensajes públicos
- Sincronización con locks para evitar condiciones de carrera
  
> [!NOTE]
>Para ejecutar el servidor necesitamos de la terminar, colocando el comando:
> ```bash
> python "server 2.py"
> ```

**Características:**
- Threading para cada cliente conectado
- Diccionario de clientes con estados
- Lista de usuarios en línea
- Manejo de desconexiones automáticas
- Comunicación JSON

### 3. **usuarios.py** - Gestor de Usuarios :busts_in_silhouette:
Aplicación independiente para administración de la base de datos:
- Agregar nuevos usuarios
- Buscar usuarios existentes
- Eliminar usuarios
- Listar todos los usuarios
- Interfaz tabbed con Tkinter

**Base de Datos:**
- SQLite3 (Usuarios.db)
- Tabla: `usuarios` (codigo, usuario)
- Librerías estándar: `tkinter`, `socket`, `threading`, `json`, `sqlite3

Base de datos usuarios.py

<img width="430" height="328" alt="Base_Sqlite" src="https://github.com/user-attachments/assets/1fa113f7-f3c9-4f60-bd6b-9459075483f5" />

## 📋 Flujo de Funcionamiento

### Cliente
```
1. Ventana de Login → Ingresa usuario
2. Validación con servidor
3. Selección de modo → Chat Privado o Chat Público
4. Chat Privado:
   - Muestra lista de usuarios en línea
   - Selecciona destinatario
   - Inicia chat privado
5. Chat Público:
   - Se conecta a sala pública
   - Recibe mensajes de todos los usuarios
6. Envío y recepción de mensajes en tiempo real
```

### Servidor
```
1. Acepta conexiones en puerto 5000
2. Para cada cliente: crea thread independiente
3. Recibe solicitudes en formato JSON
4. Valida usuario con base de datos
5. Gestiona modos de chat (privado/público)
6. Enruta mensajes según modo
7. Mantiene sincronización con locks
```

## 🎯 Funcionalidades Principales

| Función | Descripción |
|---------|-------------|
| **Chat Privado** | Comunicación punto a punto entre usuarios |
| **Chat Público** | Comunicación en tiempo real con todos los usuarios en línea |
| **Lista de Usuarios** | Visualiza quién está en línea en tiempo real |
| **Refresh** | Actualiza lista de usuarios disponibles |
| **Gestión de Usuarios** | Agregar, buscar, eliminar usuarios en BD |
| **Threading** | Manejo de múltiples conexiones simultáneas |
| **Sincronización** | Locks para evitar condiciones de carrera |

**Nota:** Este es un proyecto educativo. Para uso en producción, se recomienda implementar mejoras de seguridad y escalabilidad.


>Autor: Manuel Edgardo Barahona

