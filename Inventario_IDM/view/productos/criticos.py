
import customtkinter as ctk
from tkinter import messagebox

from view.tema import (
    FONDO,
    PANEL,
    PANEL_SECUNDARIO,
    NEGRO,
    NEGRO_HOVER,
    VINO,
    VINO_HOVER,
    TEXTO,
    TEXTO_SECUNDARIO,
    BLANCO
)


class ProductosCriticosView(ctk.CTkFrame):

    def __init__(
        self,
        master,
        controller,
        productos_controller,
        navegacion_controller
    ):
        super().__init__(master, fg_color=FONDO)

        self.controller = controller
        self.productos_controller = productos_controller
        self.navegacion_controller = navegacion_controller

        self.productos = []
        self.productos_por_opcion = {}
        self.productos_criticos = []
        self.producto_critico_seleccionado = None

        self.crear_interfaz()
        self.cargar_productos()
        self.cargar_productos_criticos()
        self.cargar_alertas()

    def crear_interfaz(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Encabezado
        encabezado = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        encabezado.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=25,
            pady=(20, 10)
        )
        encabezado.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            encabezado,
            text="Productos críticos",
            font=("Arial", 26, "bold"),
            text_color=TEXTO
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            encabezado,
            text="Volver al menú",
            width=130,
            fg_color=NEGRO,
            hover_color=NEGRO_HOVER,
            text_color=BLANCO,
            command=self.navegacion_controller.mostrar_menu
        ).grid(row=0, column=1, sticky="e")

        ctk.CTkLabel(
            self,
            text=(
                "Administra los productos esenciales del inventario. "
                "Los productos críticos generan alertas automáticas "
                "cuando su existencia cae por debajo del stock mínimo."
            ),
            text_color=TEXTO_SECUNDARIO,
            wraplength=950,
            justify="left"
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=25,
            pady=(0, 15)
        )

        # Formulario horizontal
        formulario = ctk.CTkFrame(
            self,
            fg_color=PANEL,
            corner_radius=10
        )
        formulario.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=25,
            pady=(0, 15)
        )

        formulario.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            formulario,
            text="Registrar producto crítico",
            font=("Arial", 17, "bold"),
            text_color=TEXTO
        ).grid(
            row=0,
            column=0,
            columnspan=3,
            sticky="w",
            padx=15,
            pady=(12, 8)
        )

        ctk.CTkLabel(
            formulario,
            text="Producto",
            text_color=TEXTO
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=15
        )

        self.selector_producto = ctk.CTkComboBox(
            formulario,
            values=["Cargando productos..."],
            command=self.seleccionar_producto,
            fg_color=BLANCO,
            border_color="#D5C8B8",
            button_color=NEGRO,
            button_hover_color=NEGRO_HOVER,
            text_color=TEXTO,
            dropdown_fg_color=PANEL,
            dropdown_hover_color=PANEL_SECUNDARIO,
            dropdown_text_color=TEXTO
        )
        self.selector_producto.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=15,
            pady=(5, 15)
        )

        self.boton_guardar = ctk.CTkButton(
            formulario,
            text="Registrar como crítico",
            width=180,
            fg_color=NEGRO,
            hover_color=NEGRO_HOVER,
            text_color=BLANCO,
            command=self.guardar_producto_critico
        )
        self.boton_guardar.grid(
            row=2,
            column=1,
            padx=10,
            pady=(5, 15)
        )

        ctk.CTkButton(
            formulario,
            text="Limpiar",
            width=100,
            fg_color=PANEL_SECUNDARIO,
            hover_color="#C9B397",
            text_color=TEXTO,
            command=self.limpiar_formulario
        ).grid(
            row=2,
            column=2,
            padx=(5, 15),
            pady=(5, 15)
        )

        # Lista de productos críticos
        panel_lista = ctk.CTkFrame(
            self,
            fg_color=PANEL,
            corner_radius=10
        )
        panel_lista.grid(
            row=3,
            column=0,
            sticky="nsew",
            padx=25,
            pady=(0, 15)
        )

        panel_lista.grid_columnconfigure(0, weight=1)
        panel_lista.grid_rowconfigure(1, weight=1)

        barra = ctk.CTkFrame(
            panel_lista,
            fg_color="transparent"
        )
        barra.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=12,
            pady=12
        )
        barra.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            barra,
            text="Productos registrados",
            font=("Arial", 18, "bold"),
            text_color=TEXTO
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            barra,
            text="Revisar stock",
            width=115,
            fg_color=NEGRO,
            hover_color=NEGRO_HOVER,
            text_color=BLANCO,
            command=self.revisar_stock
        ).grid(row=0, column=1, padx=(5, 0))

        ctk.CTkButton(
            barra,
            text="Actualizar",
            width=90,
            fg_color=NEGRO,
            hover_color=NEGRO_HOVER,
            text_color=BLANCO,
            command=self.actualizar_pantalla
        ).grid(row=0, column=2, padx=(5, 0))

        self.lista = ctk.CTkScrollableFrame(
            panel_lista,
            fg_color=FONDO
        )
        self.lista.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=12,
            pady=(0, 12)
        )
        self.lista.grid_columnconfigure(0, weight=1)

        # Alertas pendientes
        panel_alertas = ctk.CTkFrame(
            self,
            fg_color=PANEL,
            corner_radius=10
        )
        panel_alertas.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=25,
            pady=(0, 20)
        )
        panel_alertas.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            panel_alertas,
            text="Alertas pendientes",
            font=("Arial", 17, "bold"),
            text_color=TEXTO
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=(12, 5)
        )

        self.lista_alertas = ctk.CTkScrollableFrame(
            panel_alertas,
            height=110,
            fg_color=FONDO
        )
        self.lista_alertas.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=12,
            pady=(0, 12)
        )
        self.lista_alertas.grid_columnconfigure(0, weight=1)

    # --------------------------------------------------
    # PRODUCTOS
    # --------------------------------------------------

    def cargar_productos(self):
        self.productos = self.productos_controller.obtener_productos()
        self.productos_por_opcion = {}

        opciones = []

        for producto in self.productos:
            producto_id = producto[0]
            codigo = producto[1] or "Sin código"
            nombre = producto[2]

            opcion = f"{codigo} | {nombre} (ID: {producto_id})"

            opciones.append(opcion)
            self.productos_por_opcion[opcion] = producto_id

        if opciones:
            self.selector_producto.configure(values=opciones)

            if self.selector_producto.get() not in opciones:
                self.selector_producto.set(opciones[0])
        else:
            self.selector_producto.configure(
                values=["No hay productos disponibles"]
            )
            self.selector_producto.set("No hay productos disponibles")

    def seleccionar_producto(self, opcion):
        producto_id = self.productos_por_opcion.get(opcion)

        if producto_id is None:
            return

        registro = (
            self.controller
            .obtener_producto_critico_por_producto_id(producto_id)
        )

        self.producto_critico_seleccionado = (
            producto_id if registro else None
        )

        if registro:
            if registro[2]:
                self.boton_guardar.configure(
                    text="Producto ya registrado"
                )
            else:
                self.boton_guardar.configure(
                    text="Reactivar producto crítico"
                )
        else:
            self.boton_guardar.configure(
                text="Registrar como crítico"
            )

    def guardar_producto_critico(self):
        opcion = self.selector_producto.get()
        producto_id = self.productos_por_opcion.get(opcion)

        if producto_id is None:
            messagebox.showwarning(
                "Producto requerido",
                "Selecciona un producto existente."
            )
            return

        try:
            existente = (
                self.controller
                .obtener_producto_critico_por_producto_id(producto_id)
            )

            if existente is None:
                self.controller.crear_producto_critico(producto_id)
                mensaje = "El producto se registró como crítico."

            elif existente[2] == 0:
                resultado = self.controller.actualizar_producto_critico(
                    producto_id,
                    activo=True
                )

                if not resultado:
                    messagebox.showerror(
                        "Error",
                        "No se pudo reactivar el producto crítico."
                    )
                    return

                mensaje = "El producto crítico fue reactivado."

            else:
                messagebox.showinfo(
                    "Productos críticos",
                    "Este producto ya está registrado como crítico."
                )
                return

            self.producto_critico_seleccionado = producto_id

            self.cargar_productos_criticos()
            self.cargar_alertas()
            self.seleccionar_producto(opcion)

            messagebox.showinfo(
                "Productos críticos",
                mensaje
            )

        except Exception as error:
            messagebox.showerror(
                "No se pudo guardar",
                f"Ocurrió un error:\n{error}"
            )

    def cargar_productos_criticos(self):
        for widget in self.lista.winfo_children():
            widget.destroy()

        self.productos_criticos = (
            self.controller.obtener_productos_criticos(
                solo_activos=True
            )
        )

        if not self.productos_criticos:
            ctk.CTkLabel(
                self.lista,
                text="Todavía no hay productos críticos registrados.",
                text_color=TEXTO_SECUNDARIO
            ).grid(
                row=0,
                column=0,
                padx=10,
                pady=15,
                sticky="w"
            )
            return

        for fila, producto in enumerate(self.productos_criticos):

            (
                registro_id,
                producto_id,
                codigo,
                nombre,
                descripcion,
                stock,
                stock_minimo,
                unidad_id,
                unidad,
                activo,
                fecha
            ) = producto

            tarjeta = ctk.CTkFrame(
                self.lista,
                fg_color=PANEL,
                corner_radius=8
            )
            tarjeta.grid(
                row=fila,
                column=0,
                sticky="ew",
                padx=3,
                pady=5
            )

            tarjeta.grid_columnconfigure(0, weight=1)

            unidad_texto = unidad or "sin unidad"

            ctk.CTkLabel(
                tarjeta,
                text=f"{codigo or 'Sin código'} · {nombre}",
                font=("Arial", 15, "bold"),
                text_color=TEXTO,
                anchor="w"
            ).grid(
                row=0,
                column=0,
                sticky="ew",
                padx=10,
                pady=(8, 2)
            )

            ctk.CTkLabel(
                tarjeta,
                text=(
                    f"Stock actual: {stock:g} {unidad_texto}  |  "
                    f"Stock mínimo: {stock_minimo:g} {unidad_texto}"
                ),
                anchor="w",
                text_color=TEXTO_SECUNDARIO
            ).grid(
                row=1,
                column=0,
                sticky="ew",
                padx=10,
                pady=(0, 8)
            )

            acciones = ctk.CTkFrame(
                tarjeta,
                fg_color="transparent"
            )
            acciones.grid(
                row=0,
                column=1,
                rowspan=2,
                padx=8,
                pady=8
            )

            ctk.CTkButton(
                acciones,
                text="Desactivar",
                width=90,
                fg_color=VINO,
                hover_color=VINO_HOVER,
                text_color=BLANCO,
                command=lambda pid=producto_id: self.desactivar_producto(pid)
            ).pack()

    def desactivar_producto(self, producto_id):
        confirmar = messagebox.askyesno(
            "Desactivar producto crítico",
            "¿Deseas desactivar este producto crítico?\n"
            "El producto seguirá existiendo en el inventario."
        )

        if not confirmar:
            return

        resultado = self.controller.desactivar_producto_critico(
            producto_id
        )

        if resultado:
            self.limpiar_formulario()
            self.cargar_productos_criticos()
            self.cargar_alertas()

            messagebox.showinfo(
                "Productos críticos",
                "El producto dejó de estar en la lista de críticos."
            )
        else:
            messagebox.showwarning(
                "Sin cambios",
                "No se encontró un registro para desactivar."
            )

    # --------------------------------------------------
    # ALERTAS
    # --------------------------------------------------

    def revisar_stock(self):
        try:
            resultado = (
                self.controller.revisar_stock_productos_criticos()
            )

            self.cargar_productos_criticos()
            self.cargar_alertas()

            messagebox.showinfo(
                "Revisión terminada",
                f"Productos revisados: {resultado['revisados']}\n"
                f"Alertas creadas: {resultado['alertas_creadas']}\n"
                f"Alertas actualizadas: {resultado['alertas_actualizadas']}\n"
                f"Alertas resueltas: {resultado['alertas_resueltas']}"
            )

        except Exception as error:
            messagebox.showerror(
                "Error en la revisión",
                f"No se pudo revisar el stock:\n{error}"
            )

    def cargar_alertas(self):
        for widget in self.lista_alertas.winfo_children():
            widget.destroy()

        alertas = self.controller.obtener_alertas_pendientes()

        if not alertas:
            ctk.CTkLabel(
                self.lista_alertas,
                text="No hay alertas pendientes.",
                text_color=TEXTO_SECUNDARIO
            ).grid(
                row=0,
                column=0,
                sticky="w",
                padx=8,
                pady=8
            )
            return

        for fila, alerta in enumerate(alertas):

            (
                alerta_id,
                producto_id,
                codigo,
                nombre,
                stock,
                stock_minimo,
                fecha,
                estado
            ) = alerta

            renglon = ctk.CTkFrame(
                self.lista_alertas,
                fg_color=PANEL,
                corner_radius=8
            )
            renglon.grid(
                row=fila,
                column=0,
                sticky="ew",
                padx=3,
                pady=4
            )

            renglon.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                renglon,
                text=(
                    f"{codigo or 'Sin código'} · {nombre}: "
                    f"stock {stock:g}, mínimo {stock_minimo:g} · {fecha}"
                ),
                anchor="w",
                text_color=TEXTO,
                wraplength=650
            ).grid(
                row=0,
                column=0,
                sticky="ew",
                padx=8,
                pady=8
            )

            ctk.CTkButton(
                renglon,
                text="Resolver",
                width=85,
                fg_color=NEGRO,
                hover_color=NEGRO_HOVER,
                text_color=BLANCO,
                command=lambda aid=alerta_id: self.resolver_alerta(aid)
            ).grid(
                row=0,
                column=1,
                padx=8,
                pady=5
            )

    def resolver_alerta(self, alerta_id):
        confirmar = messagebox.askyesno(
            "Resolver alerta",
            "¿Marcar esta alerta como resuelta?"
        )

        if not confirmar:
            return

        resultado = self.controller.resolver_alerta(alerta_id)

        if resultado:
            self.cargar_alertas()

            messagebox.showinfo(
                "Alertas",
                "La alerta se marcó como resuelta."
            )

    # --------------------------------------------------
    # UTILIDADES
    # --------------------------------------------------

    def limpiar_formulario(self):
        self.producto_critico_seleccionado = None

        if self.productos_por_opcion:
            primera_opcion = next(iter(self.productos_por_opcion))
            self.selector_producto.set(primera_opcion)

        self.boton_guardar.configure(
            text="Registrar como crítico"
        )

    def actualizar_pantalla(self):
        self.cargar_productos()
        self.cargar_productos_criticos()
        self.cargar_alertas()
