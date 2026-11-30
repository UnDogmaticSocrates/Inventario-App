
import math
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
    BLANCO,
    BORDE
)


class AgregarProductoView(ctk.CTkFrame):

    def __init__(
        self,
        master,
        productos_controller,
        unidades_controller,
        categorias_controller,
        navegacion_controller,
        producto_id=None
    ):
        super().__init__(master, fg_color=FONDO)

        self.productos_controller = productos_controller
        self.unidades_controller = unidades_controller
        self.categorias_controller = categorias_controller
        self.navegacion_controller = navegacion_controller
        self.producto_id = producto_id

        self.unidades_disponibles = {}
        self.categorias_disponibles = {}
        self.descripcion_actual = None

        self.crear_interfaz()

        if self.producto_id is not None:
            self.cargar_producto()

    def crear_interfaz(self):

        es_edicion = self.producto_id is not None

        self.grid_columnconfigure(0, weight=1)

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
            pady=(30, 20)
        )

        ctk.CTkLabel(
            encabezado,
            text="Editar producto" if es_edicion else "Agregar producto",
            font=("Arial", 26, "bold"),
            text_color=TEXTO
        ).pack(anchor="w")

        ctk.CTkLabel(
            encabezado,
            text=(
                "Modifica la información del producto."
                if es_edicion
                else "Registra un nuevo producto en el inventario."
            ),
            font=("Arial", 12),
            text_color=TEXTO_SECUNDARIO
        ).pack(anchor="w", pady=(5, 0))

        # Formulario
        formulario = ctk.CTkFrame(
            self,
            fg_color=PANEL,
            corner_radius=12
        )
        formulario.grid(
            row=1,
            column=0,
            sticky="new",
            padx=30,
            pady=10
        )

        for columna in range(4):
            formulario.grid_columnconfigure(
                columna,
                weight=1
            )

        # Código
        self.codigo_entry = self.crear_campo(
            formulario,
            "Código",
            "Código del producto",
            0,
            0
        )

        # Nombre
        self.nombre_entry = self.crear_campo(
            formulario,
            "Nombre",
            "Nombre del producto",
            0,
            1
        )

        # Unidades disponibles
        unidades = self.unidades_controller.obtener_unidades()

        self.unidades_disponibles = {
            nombre: id_unidad
            for id_unidad, nombre in unidades
        }

        self.unidad_selector = self.crear_selector(
            formulario,
            "Unidad",
            list(self.unidades_disponibles.keys()),
            0,
            2
        )

        if unidades:
            self.unidad_selector.set(unidades[0][1])
        else:
            self.unidad_selector.set("Registra una unidad primero")
            self.unidad_selector.configure(state="disabled")

        # Categorías disponibles
        categorias = self.categorias_controller.obtener_categorias()

        self.categorias_disponibles = {
            nombre: id_categoria
            for id_categoria, nombre, descripcion in categorias
        }

        self.categoria_selector = self.crear_selector(
            formulario,
            "Categoría",
            list(self.categorias_disponibles.keys()),
            0,
            3
        )

        if categorias:
            self.categoria_selector.set(categorias[0][1])
        else:
            self.categoria_selector.set("Registra una categoría primero")
            self.categoria_selector.configure(state="disabled")

        # Existencia actual
        self.cantidad_inicial_entry = self.crear_campo(
            formulario,
            "Existencia actual",
            "Cantidad disponible",
            1,
            0
        )

        if es_edicion:
            self.cantidad_inicial_entry.configure(
                state="disabled"
            )

        # Existencia mínima
        self.stock_minimo_entry = self.crear_campo(
            formulario,
            "Existencia mínima",
            "Mínimo para reabastecimiento",
            1,
            1
        )
        self.stock_minimo_entry.insert(0, "0")

        # Ubicación
        self.ubicacion_entry = self.crear_campo(
            formulario,
            "Ubicación (opcional)",
            "Ej. B1C3",
            1,
            2
        )

        # Precio
        self.precio_entry = self.crear_campo(
            formulario,
            "Precio (opcional)",
            "Precio del producto",
            1,
            3
        )

        # Nota sobre edición
        if es_edicion:
            ctk.CTkLabel(
                formulario,
                text="La existencia se modifica desde los movimientos de inventario.",
                text_color=TEXTO_SECUNDARIO,
                font=("Arial", 11),
                wraplength=750,
                justify="left"
            ).grid(
                row=2,
                column=0,
                columnspan=4,
                sticky="w",
                padx=15,
                pady=(5, 15)
            )

        # Botones
        botones = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        botones.grid(
            row=2,
            column=0,
            sticky="e",
            padx=30,
            pady=20
        )

        ctk.CTkButton(
            botones,
            text="Regresar al inventario",
            width=170,
            height=40,
            fg_color=PANEL_SECUNDARIO,
            hover_color=BORDE,
            text_color=TEXTO,
            command=self.navegacion_controller.mostrar_productos
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            botones,
            text="Guardar cambios" if es_edicion else "Agregar producto",
            width=170,
            height=40,
            fg_color=NEGRO,
            hover_color=NEGRO_HOVER,
            text_color=BLANCO,
            command=self.guardar_producto
        ).pack(side="left")

    def crear_campo(
        self,
        parent,
        etiqueta,
        placeholder,
        fila,
        columna
    ):
        contenedor = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )
        contenedor.grid(
            row=fila,
            column=columna,
            sticky="ew",
            padx=12,
            pady=12
        )

        ctk.CTkLabel(
            contenedor,
            text=etiqueta,
            font=("Arial", 12, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", pady=(0, 6))

        entrada = ctk.CTkEntry(
            contenedor,
            placeholder_text=placeholder,
            height=38,
            fg_color=BLANCO,
            border_color=BORDE,
            text_color=TEXTO,
            placeholder_text_color=TEXTO_SECUNDARIO,
            corner_radius=7
        )
        entrada.pack(fill="x")

        return entrada

    def crear_selector(
        self,
        parent,
        etiqueta,
        valores,
        fila,
        columna
    ):
        contenedor = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )
        contenedor.grid(
            row=fila,
            column=columna,
            sticky="ew",
            padx=12,
            pady=12
        )

        ctk.CTkLabel(
            contenedor,
            text=etiqueta,
            font=("Arial", 12, "bold"),
            text_color=TEXTO
        ).pack(anchor="w", pady=(0, 6))

        selector = ctk.CTkComboBox(
            contenedor,
            values=valores,
            state="readonly",
            height=38,
            fg_color=BLANCO,
            border_color=BORDE,
            text_color=TEXTO,
            button_color=NEGRO,
            button_hover_color=NEGRO_HOVER,
            dropdown_fg_color=BLANCO,
            dropdown_text_color=TEXTO,
            corner_radius=7
        )
        selector.pack(fill="x")

        return selector

    def cargar_producto(self):

        try:
            producto = (
                self.productos_controller.obtener_producto_por_id(
                    self.producto_id
                )
            )

            if producto is None or producto[9] != 1:
                messagebox.showerror(
                    "Producto no disponible",
                    "El producto no existe o está desactivado.",
                    parent=self
                )
                self.navegacion_controller.mostrar_productos()
                return

            # Estructura:
            # 0 id
            # 1 codigo
            # 2 nombre
            # 3 precio
            # 4 stock
            # 5 unidad_id
            # 6 ubicacion
            # 7 categoria_id
            # 8 proveedor_id
            # 9 activo
            # 10 stock_minimo
            # 11 descripcion

            self.codigo_entry.insert(
                0,
                producto[1] or ""
            )

            self.nombre_entry.insert(
                0,
                producto[2] or ""
            )

            # Precio opcional
            if producto[3] is not None:
                self.precio_entry.insert(
                    0,
                    str(producto[3])
                )

            # Existencia actual: solo lectura durante edición
            self.cantidad_inicial_entry.insert(
                0,
                str(producto[4] or 0)
            )

            # Unidad
            unidad_id = producto[5]

            for nombre, id_unidad in self.unidades_disponibles.items():
                if id_unidad == unidad_id:
                    self.unidad_selector.set(nombre)
                    break

            # Ubicación
            self.ubicacion_entry.insert(
                0,
                producto[6] or ""
            )

            # Categoría
            categoria_id = producto[7]

            for nombre, id_categoria in self.categorias_disponibles.items():
                if id_categoria == categoria_id:
                    self.categoria_selector.set(nombre)
                    break

            # Existencia mínima
            self.stock_minimo_entry.delete(0, "end")
            self.stock_minimo_entry.insert(
                0,
                str(producto[10] or 0)
            )

            # Conservar descripción sin mostrarla en la interfaz
            self.descripcion_actual = producto[11]

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"No fue posible cargar el producto.\n\n{error}",
                parent=self
            )
            self.navegacion_controller.mostrar_productos()

    def guardar_producto(self):

        codigo = self.codigo_entry.get().strip()
        nombre = self.nombre_entry.get().strip()
        precio_texto = self.precio_entry.get().strip()
        ubicacion = self.ubicacion_entry.get().strip()

        # Código y nombre obligatorios
        if not codigo or not nombre:
            messagebox.showwarning(
                "Campos obligatorios",
                "Completa el código y nombre del producto.",
                parent=self
            )
            return

        # Existencia mínima
        stock_minimo_texto = self.stock_minimo_entry.get().strip()

        try:
            stock_minimo = float(stock_minimo_texto)

            if not math.isfinite(stock_minimo) or stock_minimo < 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Existencia mínima inválida",
                "Introduce un número válido y no negativo.",
                parent=self
            )
            return

        # Unidad y categoría
        unidad_id = self.unidades_disponibles.get(
            self.unidad_selector.get()
        )

        categoria_id = self.categorias_disponibles.get(
            self.categoria_selector.get()
        )

        if unidad_id is None:
            messagebox.showwarning(
                "Unidad inválida",
                "Selecciona una unidad válida.",
                parent=self
            )
            return

        if categoria_id is None:
            messagebox.showwarning(
                "Categoría inválida",
                "Selecciona una categoría válida.",
                parent=self
            )
            return

        # Precio opcional
        precio = None

        if precio_texto:
            try:
                precio = float(precio_texto)

                if not math.isfinite(precio) or precio < 0:
                    raise ValueError

            except ValueError:
                messagebox.showwarning(
                    "Precio inválido",
                    "El precio debe ser un número válido y no negativo.",
                    parent=self
                )
                return

        # Existencia inicial: solo al crear
        cantidad_inicial = None
        registrar_existencia_inicial = False

        if self.producto_id is None:

            cantidad_texto = (
                self.cantidad_inicial_entry.get().strip()
            )

            try:
                cantidad_inicial = float(cantidad_texto)

                if (
                    not math.isfinite(cantidad_inicial)
                    or cantidad_inicial < 0
                ):
                    raise ValueError

            except ValueError:
                messagebox.showwarning(
                    "Existencia inválida",
                    "La existencia actual debe ser un número válido y no negativo.",
                    parent=self
                )
                return

            registrar_existencia_inicial = True

        # Guardar
        try:

            if self.producto_id is None:

                resultado = self.productos_controller.crear_producto(
                    codigo,
                    nombre,
                    precio,
                    unidad_id,
                    ubicacion,
                    categoria_id,
                    cantidad_inicial,
                    registrar_existencia_inicial,
                    stock_minimo,
                    None
                )

                accion = "agregó"

            else:

                resultado = self.productos_controller.actualizar_producto(
                    self.producto_id,
                    codigo,
                    nombre,
                    precio,
                    unidad_id,
                    ubicacion,
                    categoria_id,
                    stock_minimo,
                    self.descripcion_actual
                )

                accion = "actualizó"

            if resultado:
                messagebox.showinfo(
                    "Operación exitosa",
                    f"Se {accion} correctamente el producto '{nombre}'.",
                    parent=self
                )

                self.navegacion_controller.mostrar_productos()

            else:
                messagebox.showwarning(
                    "Sin cambios",
                    "No se encontró un producto activo para modificar.",
                    parent=self
                )

        except Exception as error:
            messagebox.showerror(
                "Error al guardar",
                f"No fue posible guardar el producto.\n\nDetalle: {error}",
                parent=self
            )
