import sqlite3
from tkinter import *
from tkinter import messagebox

DB_NAME = "formulario.db"

def ejecutar_sql(query, params=(), fetch=False, commit=False):
    """Ejecuta consultas SQL de forma segura y con manejo automático de conexión."""
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            if commit:
                conn.commit()
            if fetch:
                return cursor.fetchall()
            return cursor.rowcount
    except sqlite3.Error as e:
        messagebox.showerror("Error BD", f"Ocurrió un error en la base de datos:\n{e}")
        return None
#funcion crear
def crear_bd():
    ejecutar_sql("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        apellido TEXT NOT NULL,
        direccion TEXT,
        contraseña TEXT,
        comentario TEXT
    )
    """, commit=True)
    messagebox.showinfo("BD", "Base de datos creada correctamente")

def validar_campos():
    """Valida que los campos requeridos tengan datos."""
    if not cuadronombre.get().strip() or not cuadroapellido.get().strip():
        messagebox.showerror("Error", "Nombre y apellido son obligatorios")
        return False
    return True

def insertar_usuario():
    if not validar_campos():
        return
    datos = (
        cuadronombre.get().strip(),
        cuadroapellido.get().strip(),
        cuadrodireccion.get().strip(),
        cuadrocontraseña.get().strip(),
        cuadrocomentario.get("1.0", END).strip()
    )
    ejecutar_sql(
        "INSERT INTO usuarios (nombre, apellido, direccion, contraseña, comentario) VALUES (?, ?, ?, ?, ?)",
        datos, commit=True
    )
    messagebox.showinfo("Éxito", "Usuario insertado correctamente")

def leer_usuario():
    id_usuario = cuadroID.get().strip()
    if not id_usuario.isdigit():
        messagebox.showerror("Error", "Ingrese un ID válido")
        return
    registro = ejecutar_sql("SELECT * FROM usuarios WHERE id=?", (id_usuario,), fetch=True)
    if registro:
        registro = registro[0]
        cuadronombre.delete(0, END)
        cuadroapellido.delete(0, END)
        cuadrodireccion.delete(0, END)
        cuadrocontraseña.delete(0, END)
        cuadrocomentario.delete("1.0", END)

        cuadronombre.insert(0, registro[1])
        cuadroapellido.insert(0, registro[2])
        cuadrodireccion.insert(0, registro[3] or "")
        cuadrocontraseña.insert(0, registro[4] or "")
        cuadrocomentario.insert("1.0", registro[5] or "")
    else:
        messagebox.showinfo("Sin resultados", f"No se encontró un usuario con ID {id_usuario}")

def actualizar_usuario():
    id_usuario = cuadroID.get().strip()
    if not id_usuario.isdigit():
        messagebox.showerror("Error", "Ingrese un ID válido")
        return
    if not validar_campos():
        return
    datos = (
        cuadronombre.get().strip(),
        cuadroapellido.get().strip(),
        cuadrodireccion.get().strip(),
        cuadrocontraseña.get().strip(),
        cuadrocomentario.get("1.0", END).strip(),
        id_usuario
    )
    filas_afectadas = ejecutar_sql("""
        UPDATE usuarios
        SET nombre=?, apellido=?, direccion=?, contraseña=?, comentario=?
        WHERE id=?
    """, datos, commit=True)
    if filas_afectadas == 0:
        messagebox.showwarning("Atención", "No se encontró el usuario para actualizar")
    else:
        messagebox.showinfo("Éxito", "Usuario actualizado correctamente")

def borrar_usuario():
    id_usuario = cuadroID.get().strip()
    if not id_usuario.isdigit():
        messagebox.showerror("Error", "Ingrese un ID válido")
        return
    filas_afectadas = ejecutar_sql("DELETE FROM usuarios WHERE id=?", (id_usuario,), commit=True)
    if filas_afectadas == 0:
        messagebox.showwarning("Atención", "No se encontró el usuario para borrar")
    else:
        messagebox.showinfo("Éxito", "Usuario borrado correctamente")

def borrar_todos():
    if messagebox.askyesno("Confirmar", "¿Seguro que quieres borrar TODOS los usuarios?"):
        ejecutar_sql("DELETE FROM usuarios", commit=True)
        ejecutar_sql("DELETE FROM sqlite_sequence WHERE name='usuarios'", commit=True)
        messagebox.showinfo("Éxito", "Todos los usuarios fueron borrados y los IDs reiniciados")

# --- Interfaz gráfica ---
root = Tk()
root.title("Gestión de Usuarios")

Label(root, text="ID:").grid(row=0, column=0, sticky=W)
cuadroID = Entry(root)
cuadroID.grid(row=0, column=1)

Label(root, text="Nombre:").grid(row=1, column=0, sticky=W)
cuadronombre = Entry(root)
cuadronombre.grid(row=1, column=1)

Label(root, text="Apellido:").grid(row=2, column=0, sticky=W)
cuadroapellido = Entry(root)
cuadroapellido.grid(row=2, column=1)

Label(root, text="Dirección:").grid(row=3, column=0, sticky=W)
cuadrodireccion = Entry(root)
cuadrodireccion.grid(row=3, column=1)

Label(root, text="Contraseña:").grid(row=4, column=0, sticky=W)
cuadrocontraseña = Entry(root, show="*")
cuadrocontraseña.grid(row=4, column=1)

Label(root, text="Comentario:").grid(row=5, column=0, sticky=W)
#cuadrocomentario = Text(root, width=30, height=5)
#cuadrocomentario.grid(row=5, column=1)

scroll_comentario = Scrollbar(frame_comentario, orient=VERTICAL)
cuadrocomentario = Text(frame_comentario, width=30, height=5, yscrollcommand=scroll_comentario.set)


scroll_comentario.config(command=cuadrocomentario.yview)

Button(root, text="Crear BD", command=crear_bd).grid(row=6, column=0, pady=5)
Button(root, text="Insertar", command=insertar_usuario).grid(row=6, column=1, pady=5)
Button(root, text="Leer", command=leer_usuario).grid(row=7, column=0, pady=5)
Button(root, text="Actualizar", command=actualizar_usuario).grid(row=7, column=1, pady=5)
Button(root, text="Borrar", command=borrar_usuario).grid(row=8, column=0, pady=5)
Button(root, text="Borrar Todo", command=borrar_todos).grid(row=8, column=1, pady=5)

scroll_comentario.pack(side=RIGHT, fill=Y)
cuadrocomentario.pack(side=LEFT, fill=BOTH)

root.mainloop()

