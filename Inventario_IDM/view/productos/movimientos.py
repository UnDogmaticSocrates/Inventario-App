from datetime import date
import customtkinter as ctk
from tkinter import messagebox

from view.tema import (
    FONDO, PANEL, PANEL_SECUNDARIO,
    NEGRO, NEGRO_HOVER,
    TEXTO, TEXTO_SECUNDARIO,
    BLANCO, BORDE
)


class MovimientosView(ctk.CTkFrame):

    def __init__(self, master, productos_controller, navegacion_controller):
        super().__init__(master, fg_color=FONDO)

        self.productos_controller = productos_controller
        self.navegacion_controller = navegacion_controller
        self.productos = []

        self.crear_interfaz()
        self.cargar_productos()

    def crear_interfaz(self):

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Encabezado
        encabezado = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        encabezado.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=30,
            pady=(25, 15)
        )

        ctk.CTkLabel(
            encabezado,
            text="Movimientos de inventario",
            font=("Arial", 26, "bold"),
            text_color=TEXTO
        ).pack(anchor="w")

        ctk.CTkLabel(
            encabezado,
            text="Registra entradas, salidas y ajustes de existencias.",
            font=("Arial", 13),
            text_color=TEXTO_SECUNDARIO
        ).pack(anchor="w", pady=(4, 0))

        # Contenedor principal
        contenido = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        contenido.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=30,
            pady=10
        )

        contenido.grid_columnconfigure(0, weight=1)
        contenido.grid_columnconfigure(1, weight=1)
        contenido.grid_rowconfigure(0, weight=1)

        # Panel izquierdo: producto
        panel_producto = ctk.CTkFrame(
            contenido,
            fg_color=PANEL,
            corner_radius=12
        )
        panel_producto.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 10),
            pady=0
        )

        panel_producto.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            panel_producto,
            text="Producto",
            font=("Arial", 18, "bold"),
            text_color=TEXTO
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(20, 15)
        )

        ctk.CTkLabel(
            panel_producto,
            text="Selecciona el producto",
            font=("Arial", 13),
            text_color=TEXTO_SECUNDARIO
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=20,
            pady=(0, 5)
        )

        self.producto_combo = ctk.CTkComboBox(
            panel_producto,
            values=["Cargando productos"],
            command=self.actualizar_stock,
            fg_color=BLANCO,
            text_color=TEXTO,
            border_color=BORDE,
            button_color=NEGRO,
            button_hover_color=NEGRO_HOVER,
            dropdown_fg_color=BLANCO,
            dropdown_text_color=TEXTO,
            dropdown_hover_color=PANEL_SECUNDARIO
        )
        self.producto_combo.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 20)
        )

        # Existencia actual
        stock_frame = ctk.CTkFrame(
            panel_producto,
            fg_color=PANEL_SECUNDARIO,
            corner_radius=10
        )
        stock_frame.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=20,
            pady=(5, 20)
        )

        ctk.CTkLabel(
            stock_frame,
            text="Existencia actual",
            font=("Arial", 13),
            text_color=TEXTO_SECUNDARIO
        ).pack(
            anchor="w",
            padx=15,
            pady=(12, 2)
        )

        self.stock_label = ctk.CTkLabel(
            stock_frame,
            text="--",
            font=("Arial", 25, "bold"),
            text_color=NEGRO
        )
        self.stock_label.pack(
            anchor="w",
            padx=15,
            pady=(0, 12)
        )

        # Panel derecho: movimiento
        panel_movimiento = ctk.CTkFrame(
            contenido,
            fg_color=PANEL,
            corner_radius=12
        )
        panel_movimiento.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(10, 0),
            pady=0
        )

        panel_movimiento.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            panel_movimiento,
            text="Registrar movimiento",
            font=("Arial", 18, "bold"),
            text_color=TEXTO
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(20, 15)
        )

        ctk.CTkLabel(
            panel_movimiento,
            text="Tipo de movimiento",
            font=("Arial", 13),
            text_color=TEXTO_SECUNDARIO
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=20,
            pady=(0, 5)
        )

        self.tipo_combo = ctk.CTkComboBox(
            panel_movimiento,
            values=["Entrada", "Salida", "Ajuste Positivo, Ajuste Negativo"],
            fg_color=BLANCO,
            text_color=TEXTO,
            border_color=BORDE,
            button_color=NEGRO,
            button_hover_color=NEGRO_HOVER,
            dropdown_fg_color=BLANCO,
            dropdown_text_color=TEXTO,
            dropdown_hover_color=PANEL_SECUNDARIO,
            command=self.actualizar_etiqueta_cantidad
        )
        self.tipo_combo.set("entrada")
        self.tipo_combo.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 15)
        )
        
        ctk.CTkLabel(
            panel_movimiento,
            text="Fecha del movimiento",
            font=("Arial", 13),
            text_color=TEXTO_SECUNDARIO
        ).grid(
            row=3,
            column=0,
            sticky="w",
            padx=20,
            pady=(0, 5)
        )

        self.fecha_entry = ctk.CTkEntry(
            panel_movimiento,
            placeholder_text="AAAA-MM-DD",
            fg_color=BLANCO,
            text_color=TEXTO,
            border_color=BORDE
        )
        self.fecha_entry.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 15)
        )
        self.fecha_entry.insert(0, date.today().isoformat())

        self.cantidad_label = ctk.CTkLabel(
            panel_movimiento,
            text="Cantidad",
            font=("Arial", 13),
            text_color=TEXTO_SECUNDARIO
        )
        self.cantidad_label.grid(
            row=3,
            column=0,
            sticky="w",
            padx=20,
            pady=(0, 5)
        )

        self.cantidad_entry = ctk.CTkEntry(
            panel_movimiento,
            placeholder_text="Ej. 5 o 2.5",
            fg_color=BLANCO,
            text_color=TEXTO,
            border_color=BORDE,
            placeholder_text_color=TEXTO_SECUNDARIO
        )
        self.cantidad_entry.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 15)
        )

        ctk.CTkLabel(
            panel_movimiento,
            text="Motivo",
            font=("Arial", 13),
            text_color=TEXTO_SECUNDARIO
        ).grid(
            row=5,
            column=0,
            sticky="w",
            padx=20,
            pady=(0, 5)
        )

        self.motivo_entry = ctk.CTkEntry(
            panel_movimiento,
            placeholder_text="Ej. Compra, consumo o conteo físico",
            fg_color=BLANCO,
            text_color=TEXTO,
            border_color=BORDE,
            placeholder_text_color=TEXTO_SECUNDARIO
        )
        self.motivo_entry.grid(
            row=6,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 20)
        )

        # Acciones
        acciones = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        acciones.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=30,
            pady=(5, 20)
        )

        ctk.CTkButton(
            acciones,
            text="Registrar movimiento",
            height=40,
            fg_color=NEGRO,
            hover_color=NEGRO_HOVER,
            text_color=BLANCO,
            command=self.guardar_movimiento
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            acciones,
            text="Ver historial",
            height=40,
            fg_color=NEGRO,
            hover_color=NEGRO_HOVER,
            text_color=BLANCO,
            command=self.ver_historial
        ).pack(side="left")

        ctk.CTkButton(
            acciones,
            text="Volver al menú",
            height=40,
            fg_color=NEGRO,
            hover_color=NEGRO_HOVER,
            text_color=BLANCO,
            command=self.navegacion_controller.mostrar_menu
        ).pack(side="right")

    def cargar_productos(self):
        self.productos = self.productos_controller.obtener_productos()

        if not self.productos:
            self.producto_combo.configure(values=["Sin productos activos"])
            self.producto_combo.set("Sin productos activos")
            return

        valores = [
            f"{producto[0]} | {producto[2]}"
            for producto in self.productos
        ]

        self.producto_combo.configure(values=valores)
        self.producto_combo.set(valores[0])
        self.actualizar_stock(valores[0])

    def obtener_id_producto(self):
        seleccionado = self.producto_combo.get()

        try:
            return int(seleccionado.split("|")[0].strip())
        except (ValueError, IndexError):
            return None

    def actualizar_stock(self, _=None):
        id_producto = self.obtener_id_producto()

        if id_producto is None:
            self.stock_label.configure(text="--")
            return

        producto = self.productos_controller.obtener_producto_por_id(
            id_producto
        )

        if producto:
            self.stock_label.configure(
                text=f"{producto[4]:g}"
            )

    def actualizar_etiqueta_cantidad(self, tipo):
        self.cantidad_label.configure(text="Cantidad")

    def guardar_movimiento(self):
        id_producto = self.obtener_id_producto()

        if id_producto is None:
            messagebox.showwarning(
                "Producto requerido",
                "Selecciona un producto válido.",
                parent=self
            )
            return

        cantidad_texto = self.cantidad_entry.get().strip()

        try:
            cantidad = float(cantidad_texto)
        except ValueError:
            messagebox.showwarning(
                "Cantidad inválida",
                "Introduce una cantidad numérica.",
                parent=self
            )
            return

        tipo = self.tipos_movimiento.get(self.tipo_combo.get())
        motivo = self.motivo_entry.get().strip() or None
        fecha_movimiento = self.fecha_entry.get().strip()

        try:
            self.productos_controller.registrar_movimiento(
                id_producto, tipo, cantidad, motivo, fecha_movimiento
            )
        except (ValueError, TypeError) as error:
            messagebox.showwarning(
                "Movimiento no registrado",
                str(error),
                parent=self
            )
            return
        except Exception as error:
            messagebox.showerror(
                "Error",
                f"No se pudo registrar el movimiento:\n{error}",
                parent=self
            )
            return

        messagebox.showinfo(
            "Movimiento registrado",
            "El inventario se actualizó correctamente.",
            parent=self
        )

        self.cantidad_entry.delete(0, "end")
        self.motivo_entry.delete(0, "end")
        self.actualizar_stock()

    def ver_historial(self):
        id_producto = self.obtener_id_producto()

        if id_producto is None:
            messagebox.showwarning(
                "Producto requerido",
                "Selecciona un producto válido.",
                parent=self
            )
            return

        historial = self.productos_controller.obtener_historial_movimientos(
            id_producto
        )

        ventana = ctk.CTkToplevel(self)
        ventana.title("Historial de movimientos")
        ventana.geometry("1050x500")
        ventana.configure(fg_color=FONDO)
        ventana.grid_columnconfigure(0, weight=1)
        ventana.grid_rowconfigure(1, weight=1)

        producto_seleccionado = (
            self.producto_combo.get().split("|", 1)[1].strip()
        )

        ctk.CTkLabel(
            ventana,
            text=f"Historial de movimientos: {producto_seleccionado}",
            font=("Arial", 20, "bold"),
            text_color=TEXTO
        ).grid(
            row=0,
            column=0,
            padx=20,
            pady=15,
            sticky="w"
        )

        tabla = ctk.CTkScrollableFrame(
            ventana,
            fg_color=PANEL,
            corner_radius=12
        )
        tabla.grid(
            row=1,
            column=0,
            padx=15,
            pady=10,
            sticky="nsew"
        )

        encabezados = [
            "ID", "Tipo", "Cantidad",
            "Existencia final", "Motivo", "Fecha de Movimiento", "Fecha de registro"
        ]

        anchos = [45, 140, 90, 120, 200, 150, 180]

        for columna, (encabezado, ancho) in enumerate(
            zip(encabezados, anchos)
        ):
            tabla.grid_columnconfigure(
                columna,
                minsize=ancho,
                weight=1
            )

            ctk.CTkLabel(
                tabla,
                text=encabezado,
                font=("Arial", 12, "bold"),
                text_color=BLANCO,
                fg_color=NEGRO,
                corner_radius=5,
                anchor="w"
            ).grid(
                row=0,
                column=columna,
                padx=5,
                pady=8,
                sticky="ew"
            )

        if not historial:
            ctk.CTkLabel(
                tabla,
                text="Este producto no tiene movimientos registrados.",
                text_color=TEXTO_SECUNDARIO
            ).grid(
                row=1,
                column=0,
                columnspan=6,
                padx=10,
                pady=20
            )
            return

        for fila, movimiento in enumerate(historial, start=1):
            (id_mov, tipo, cantidad, stock, motivo, fecha_movimiento, fecha_registro) = movimiento

            valores = [
                id_mov,
                tipo.replace("_", " ").capitalize(),
                f"{cantidad:g}",
                f"{stock:g}",
                motivo or "-",
                fecha_movimiento,
                fecha_registro
            ]

            for columna, valor in enumerate(valores):
                ctk.CTkLabel(
                    tabla,
                    text=str(valor),
                    text_color=TEXTO,
                    anchor="w"
                ).grid(
                    row=fila,
                    column=columna,
                    padx=8,
                    pady=7,
                    sticky="ew"
                )
