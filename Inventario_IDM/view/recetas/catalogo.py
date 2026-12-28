
import customtkinter as ctk
from tkinter import ttk, messagebox


class CatalogoRecetasView(ctk.CTkFrame):

    def __init__(self, master, controller):

        super().__init__(master)

        self.controller = controller

        self.categorias = {}

        self.crear_interfaz()
        self.cargar_categorias()
        self.cargar_recetas()

    # -------------------------
    # INTERFAZ
    # -------------------------

    def crear_interfaz(self):

        # -------------------------
        # ENCABEZADO
        # -------------------------

        self.encabezado = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.encabezado.pack(
            fill="x",
            padx=20,
            pady=(20, 10)
        )

        self.titulo = ctk.CTkLabel(
            self.encabezado,
            text="Catálogo de recetas",
            font=("Arial", 22, "bold")
        )
        self.titulo.pack(side="left")

        self.nueva_receta_btn = ctk.CTkButton(
            self.encabezado,
            text="Nueva receta",
            command=self.nueva_receta
        )
        self.nueva_receta_btn.pack(side="right")

        # -------------------------
        # FILTROS
        # -------------------------

        self.filtros = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.filtros.pack(
            fill="x",
            padx=20,
            pady=10
        )

        self.busqueda_entry = ctk.CTkEntry(
            self.filtros,
            placeholder_text="Buscar receta..."
        )
        self.busqueda_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        self.busqueda_entry.bind(
            "<KeyRelease>",
            lambda event: self.cargar_recetas()
        )

        self.categoria_combo = ctk.CTkComboBox(
            self.filtros,
            values=["Todas"],
            command=lambda valor: self.cargar_recetas(),
            state="readonly"
        )
        self.categoria_combo.pack(
            side="left",
            padx=5
        )

        self.categoria_combo.set("Todas")

        self.estado_combo = ctk.CTkComboBox(
            self.filtros,
            values=["Activas", "Inactivas", "Todas"],
            command=lambda valor: self.cargar_recetas(),
            state="readonly"
        )
        self.estado_combo.pack(
            side="left",
            padx=(5, 0)
        )

        self.estado_combo.set("Activas")

        # -------------------------
        # TABLA
        # -------------------------

        self.tabla_frame = ctk.CTkFrame(self)
        self.tabla_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(5, 20)
        )

        self.tabla = ttk.Treeview(
            self.tabla_frame,
            columns=(
                "id",
                "nombre",
                "categoria",
                "presentaciones",
                "estado"
            ),
            show="headings"
        )

        self.tabla.heading("id", text="ID")
        self.tabla.heading("nombre", text="Nombre")
        self.tabla.heading("categoria", text="Categoría")
        self.tabla.heading("presentaciones", text="Presentaciones")
        self.tabla.heading("estado", text="Estado")

        self.tabla.column("id", width=50, anchor="center")
        self.tabla.column("nombre", width=250)
        self.tabla.column("categoria", width=160)
        self.tabla.column("presentaciones", width=180)
        self.tabla.column("estado", width=100, anchor="center")

        scrollbar = ttk.Scrollbar(
            self.tabla_frame,
            orient="vertical",
            command=self.tabla.yview
        )

        self.tabla.configure(
            yscrollcommand=scrollbar.set
        )

        self.tabla.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.tabla.bind(
            "<Double-1>",
            lambda event: self.consultar_receta()
        )

        self.tabla.bind(
            "<<TreeviewSelect>>",
            lambda event: self.actualizar_boton_estado()
        )

        # -------------------------
        # ACCIONES
        # -------------------------

        self.acciones = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.acciones.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

        self.consultar_btn = ctk.CTkButton(
            self.acciones,
            text="Consultar",
            command=self.consultar_receta
        )
        self.consultar_btn.pack(side="left", padx=(0, 5))

        self.editar_btn = ctk.CTkButton(
            self.acciones,
            text="Editar",
            command=self.editar_receta
        )
        self.editar_btn.pack(side="left", padx=5)

        self.estado_btn = ctk.CTkButton(
            self.acciones,
            text="Desactivar",
            fg_color="transparent",
            border_width=1,
            text_color=("black", "white"),
            command=self.cambiar_estado,
            state="disabled"
        )
        self.estado_btn.pack(side="left", padx=5)

        self.eliminar_btn = ctk.CTkButton(
            self.acciones,
            text="Eliminar",
            fg_color="#8B0000",
            hover_color="#650000",
            command=self.eliminar_receta
        )
        self.eliminar_btn.pack(side="right")

        self.actualizar_boton_estado()

    # -------------------------
    # CATEGORÍAS
    # -------------------------

    def cargar_categorias(self):

        categorias = self.controller.listar_categorias()

        self.categorias = {
            categoria["nombre"]: categoria["id"]
            for categoria in categorias
        }

        valores = ["Todas"] + list(self.categorias.keys())

        self.categoria_combo.configure(
            values=valores
        )

    # -------------------------
    # CARGAR RECETAS
    # -------------------------

    def cargar_recetas(self):

        for elemento in self.tabla.get_children():
            self.tabla.delete(elemento)

        busqueda = self.busqueda_entry.get().strip() or None

        categoria = self.categoria_combo.get()

        categoria_id = self.categorias.get(categoria)

        estado = self.estado_combo.get()

        if estado == "Activas":
            activo = 1
        elif estado == "Inactivas":
            activo = 0
        else:
            activo = None

        recetas = self.controller.listar_recetas(
            busqueda=busqueda,
            categoria_id=categoria_id,
            activo=activo
        )

        for receta in recetas:

            estado_texto = (
                "Activa"
                if receta["activo"]
                else "Inactiva"
            )

            self.tabla.insert(
                "",
                "end",
                values=(
                    receta["id"],
                    receta["nombre"],
                    receta.get("categoria") or "Sin categoría",
                    receta.get("total_presentaciones", 0),
                    estado_texto
                )
            )

        self.actualizar_boton_estado()

    # -------------------------
    # SELECCIÓN
    # -------------------------

    def obtener_receta_seleccionada(self):

        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Selección requerida",
                "Selecciona una receta."
            )
            return None

        valores = self.tabla.item(
            seleccion[0],
            "values"
        )

        return {
            "id": int(valores[0]),
            "nombre": valores[1],
            "estado": valores[4]
        }

    # -------------------------
    # ACCIONES
    # -------------------------

    def nueva_receta(self):

        messagebox.showinfo(
            "Nueva receta",
            "Aquí conectaremos el formulario de recetas."
        )

    def consultar_receta(self):

        receta = self.obtener_receta_seleccionada()

        if not receta:
            return

        datos = self.controller.obtener_receta(
            receta["id"]
        )

        if not datos:
            messagebox.showerror(
                "Error",
                "No se encontró la receta."
            )
            return

        messagebox.showinfo(
            "Consultar receta",
            f"Receta seleccionada: {receta['nombre']}"
        )

    def editar_receta(self):

        receta = self.obtener_receta_seleccionada()

        if not receta:
            return

        messagebox.showinfo(
            "Editar receta",
            "Aquí conectaremos el formulario de edición."
        )

    def cambiar_estado(self):

        receta = self.obtener_receta_seleccionada()

        if not receta:
            return

        nuevo_estado = (
            0 if receta["estado"] == "Activa" else 1
        )

        accion = (
            "desactivar"
            if nuevo_estado == 0
            else "reactivar"
        )

        confirmar = messagebox.askyesno(
            "Confirmar operación",
            f"¿Deseas {accion} la receta '{receta['nombre']}'?"
        )

        if not confirmar:
            return

        try:

            self.controller.cambiar_estado_receta(
                receta["id"],
                nuevo_estado
            )

            self.cargar_recetas()

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

    def eliminar_receta(self):

        receta = self.obtener_receta_seleccionada()

        if not receta:
            return

        confirmar = messagebox.askyesno(
            "Eliminar receta",
            f"¿Deseas eliminar definitivamente '{receta['nombre']}'?\n\n"
            "Esta operación no se puede deshacer."
        )

        if not confirmar:
            return

        try:

            self.controller.eliminar_receta(
                receta["id"]
            )

            self.cargar_recetas()

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

    # -------------------------
    # ACTUALIZAR ESTADO DEL BOTÓN
    # -------------------------

    def actualizar_boton_estado(self):

        seleccion = self.tabla.selection()

        if not seleccion:
            self.estado_btn.configure(
                text="Desactivar",
                state="disabled"
            )
            return

        valores = self.tabla.item(
            seleccion[0],
            "values"
        )

        if valores[4] == "Activa":

            self.estado_btn.configure(
                text="Desactivar",
                state="normal"
            )

        else:

            self.estado_btn.configure(
                text="Reactivar",
                state="normal"
            )
