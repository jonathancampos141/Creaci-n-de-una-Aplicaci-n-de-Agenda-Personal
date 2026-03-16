import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
from tkcalendar import DateEntry  # pip install tkcalendar
import os


class AgendaPersonal:
    def __init__(self, root):
        """
        Inicializa la aplicación de Agenda Personal
        """
        self.root = root
        self.root.title("Agenda Personal - Gestor de Eventos")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        # Lista para almacenar los eventos (formato: [id, fecha, hora, descripcion])
        self.eventos = []
        self.proximo_id = 1

        # Archivo para persistencia de datos
        self.archivo_datos = "eventos_agenda.json"

        # Cargar eventos previos
        self.cargar_eventos()

        # Configurar la interfaz
        self.configurar_interfaz()

        # Actualizar la lista al iniciar
        self.actualizar_lista_eventos()

    def configurar_interfaz(self):
        """
        Configura todos los componentes de la interfaz gráfica
        """
        # Frame principal con padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configurar pesos para redimensionamiento
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)

        # === SECCIÓN DE TÍTULO ===
        titulo_label = ttk.Label(main_frame, text="📅 AGENDA PERSONAL",
                                 font=("Arial", 16, "bold"))
        titulo_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # === SECCIÓN DE ENTRADA DE DATOS ===
        input_frame = ttk.LabelFrame(main_frame, text="Nuevo Evento", padding="10")
        input_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))

        # Fecha
        ttk.Label(input_frame, text="Fecha:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.fecha_entry = DateEntry(input_frame, width=12, background='darkblue',
                                     foreground='white', borderwidth=2, date_pattern='dd/mm/yyyy')
        self.fecha_entry.grid(row=0, column=1, padx=(0, 20), pady=5)

        # Hora
        ttk.Label(input_frame, text="Hora:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.hora_entry = ttk.Entry(input_frame, width=8)
        self.hora_entry.grid(row=0, column=3, padx=(0, 20), pady=5)
        self.hora_entry.insert(0, "09:00")  # Hora por defecto

        # Descripción
        ttk.Label(input_frame, text="Descripción:").grid(row=1, column=0, sticky=(tk.W, tk.N), pady=(10, 0))
        self.descripcion_entry = ttk.Entry(input_frame, width=50)
        self.descripcion_entry.grid(row=1, column=1, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        input_frame.columnconfigure(1, weight=1)

        # === SECCIÓN DE BOTONES DE ACCIÓN ===
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, sticky=tk.W, pady=(0, 10))

        self.btn_agregar = ttk.Button(button_frame, text="➕ Agregar Evento",
                                      command=self.agregar_evento)
        self.btn_agregar.pack(side=tk.LEFT, padx=(0, 10))

        self.btn_eliminar = ttk.Button(button_frame, text="🗑️ Eliminar Seleccionado",
                                       command=self.eliminar_evento, state="disabled")
        self.btn_eliminar.pack(side=tk.LEFT, padx=(0, 10))

        self.btn_limpiar = ttk.Button(button_frame, text="🧹 Limpiar Campos",
                                      command=self.limpiar_campos)
        self.btn_limpiar.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Separator(main_frame, orient='horizontal').grid(row=3, column=0,
                                                            columnspan=3, sticky=(tk.W, tk.E), pady=10)

        # === SECCIÓN DE LISTA DE EVENTOS ===
        lista_frame = ttk.LabelFrame(main_frame, text="Eventos Programados", padding="10")
        lista_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        lista_frame.columnconfigure(0, weight=1)
        lista_frame.rowconfigure(0, weight=1)

        # Treeview para mostrar eventos
        columnas = ("ID", "Fecha", "Hora", "Descripción")
        self.tree = ttk.Treeview(lista_frame, columns=columnas, show="headings", height=15)

        # Configurar encabezados
        self.tree.heading("ID", text="ID")
        self.tree.heading("Fecha", text="Fecha")
        self.tree.heading("Hora", text="Hora")
        self.tree.heading("Descripción", text="Descripción")

        # Configurar columnas
        self.tree.column("ID", width=50, anchor=tk.CENTER)
        self.tree.column("Fecha", width=100, anchor=tk.CENTER)
        self.tree.column("Hora", width=80, anchor=tk.CENTER)
        self.tree.column("Descripción", width=400)

        # Scrollbar para la lista
        scrollbar = ttk.Scrollbar(lista_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # Vincular selección para habilitar botón eliminar
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        # Estadísticas
        self.label_stats = ttk.Label(main_frame, text="Total de eventos: 0")
        self.label_stats.grid(row=5, column=0, sticky=tk.W)

    def agregar_evento(self):
        """
        Agrega un nuevo evento a la lista
        """
        fecha = self.fecha_entry.get_date().strftime("%d/%m/%Y")
        hora = self.hora_entry.get().strip()
        descripcion = self.descripcion_entry.get().strip()

        # Validaciones
        if not hora or not descripcion:
            messagebox.showerror("Error", "Por favor complete hora y descripción")
            return

        if len(hora) != 5 or hora[2] != ":":
            messagebox.showerror("Error", "Formato de hora inválido (HH:MM)")
            return

        # Crear nuevo evento
        evento = [self.proximo_id, fecha, hora, descripcion]
        self.eventos.append(evento)
        self.proximo_id += 1

        # Actualizar vista y guardar
        self.actualizar_lista_eventos()
        self.guardar_eventos()
        self.limpiar_campos()

        messagebox.showinfo("Éxito", "Evento agregado correctamente")

    def eliminar_evento(self):
        """
        Elimina el evento seleccionado
        """
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un evento para eliminar")
            return

        if messagebox.askyesno("Confirmar Eliminación",
                               "¿Está seguro de eliminar el evento seleccionado?"):
            item = self.tree.item(seleccion)
            evento_id = int(item['values'][0])

            # Buscar y eliminar evento
            self.eventos = [e for e in self.eventos if e[0] != evento_id]
            self.proximo_id = max([e[0] for e in self.eventos] + [1]) + 1 if self.eventos else 1

            self.actualizar_lista_eventos()
            self.guardar_eventos()
            self.btn_eliminar.config(state="disabled")

    def on_tree_select(self, event):
        """
        Habilita el botón eliminar cuando se selecciona un evento
        """
        seleccion = self.tree.selection()
        self.btn_eliminar.config(state="normal" if seleccion else "disabled")

    def actualizar_lista_eventos(self):
        """
        Actualiza la visualización de la lista de eventos
        """
        # Limpiar lista actual
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Insertar eventos
        for evento in self.eventos:
            self.tree.insert("", tk.END, values=evento)

        # Actualizar estadísticas
        total = len(self.eventos)
        self.label_stats.config(text=f"Total de eventos: {total}")

    def limpiar_campos(self):
        """
        Limpia todos los campos de entrada
        """
        self.fecha_entry.set_date(datetime.now())
        self.hora_entry.delete(0, tk.END)
        self.hora_entry.insert(0, "09:00")
        self.descripcion_entry.delete(0, tk.END)
        self.tree.selection_remove(self.tree.selection())
        self.btn_eliminar.config(state="disabled")

    def guardar_eventos(self):
        """
        Guarda los eventos en un archivo JSON
        """
        try:
            datos = {
                "proximo_id": self.proximo_id,
                "eventos": self.eventos
            }
            with open(self.archivo_datos, 'w') as f:
                json.dump(datos, f)
        except Exception as e:
            print(f"Error al guardar: {e}")

    def cargar_eventos(self):
        """
        Carga los eventos desde el archivo JSON
        """
        try:
            if os.path.exists(self.archivo_datos):
                with open(self.archivo_datos, 'r') as f:
                    datos = json.load(f)
                    self.eventos = datos.get("eventos", [])
                    self.proximo_id = datos.get("proximo_id", 1)
        except Exception as e:
            print(f"Error al cargar: {e}")
            self.eventos = []
            self.proximo_id = 1


def main():
    """
    Función principal para ejecutar la aplicación
    """
    root = tk.Tk()
    app = AgendaPersonal(root)
    root.mainloop()


if __name__ == "__main__":
    main()