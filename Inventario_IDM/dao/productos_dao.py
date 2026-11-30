import math
from base_datos.conection import conectar


def validar_precio(precio):
    if precio is None or str(precio).strip() == "":
        return None

    try:
        precio = float(precio)
    except (TypeError, ValueError):
        raise ValueError("El precio debe ser numérico.")

    if not math.isfinite(precio) or precio < 0:
        raise ValueError("El precio debe ser válido y no negativo.")

    return precio

def crear_producto(
    codigo, nombre, precio, unidad_id, ubicacion, categoria_id,
    cantidad_inicial=None,
    registrar_existencia_inicial=True,
    stock_minimo=0,
    descripcion=None
):
    try:
        stock_minimo = float(stock_minimo)
    except (TypeError, ValueError):
        raise ValueError("La existencia mínima debe ser numérica.")

    if not math.isfinite(stock_minimo) or stock_minimo < 0:
        raise ValueError(
            "La existencia mínima debe ser válida y no negativa."
        )
        
    precio = validar_precio(precio)

    if registrar_existencia_inicial:
        if cantidad_inicial is None:
            raise ValueError("Indica la existencia inicial.")

        try:
            cantidad_inicial = float(cantidad_inicial)
        except (TypeError, ValueError):
            raise ValueError("La existencia inicial debe ser numérica.")

        if not math.isfinite(cantidad_inicial) or cantidad_inicial < 0:
            raise ValueError(
                "Ingrese un número válido que no sea negativo."
            )
    else:
        cantidad_inicial = 0

    conexion = conectar()

    try:
        cursor = conexion.execute("""
            INSERT INTO productos (
                codigo, nombre, precio, stock,
                unidad_id, ubicacion, categoria_id, stock_minimo, descripcion
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            codigo,
            nombre,
            precio,
            cantidad_inicial,
            unidad_id,
            ubicacion,
            categoria_id,
            stock_minimo,
            descripcion
        ))

        id_producto = cursor.lastrowid

        if registrar_existencia_inicial:
            conexion.execute("""
                INSERT INTO movimientos_inventario (
                    producto_id, tipo, cantidad, stock_resultante, motivo
                )
                VALUES (?, 'existencia_inicial', ?, ?, ?)
            """, (
                id_producto,
                cantidad_inicial,
                cantidad_inicial,
                "conteo inicial"
            ))

        conexion.commit()
        return True

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()    


def obtener_productos():
    conexion = conectar()

    try:
        cursor = conexion.execute("""
            SELECT
                id, codigo, nombre, precio, stock,
                unidad_id, ubicacion, categoria_id,
                proveedor_id, activo, stock_minimo, descripcion
            FROM productos
            WHERE activo = 1
            ORDER BY nombre COLLATE NOCASE
        """)
        return cursor.fetchall()

    finally:
        conexion.close()


def obtener_producto_por_id(id_producto):
    conexion = conectar()

    try:
        cursor = conexion.execute("""
            SELECT *
            FROM productos
            WHERE id = ?
        """, (id_producto,))
        return cursor.fetchone()

    finally:
        conexion.close()


def actualizar_producto(
    id_producto, codigo, nombre, precio,
    unidad_id, ubicacion, categoria_id, stock_minimo=0, descripcion=None
):

    try:
        stock_minimo = float(stock_minimo)
    except (TypeError, ValueError):
        raise ValueError("La existencia mínima debe ser numérica.")

    if not math.isfinite(stock_minimo) or stock_minimo < 0:
        raise ValueError(
            "La existencia mínima debe ser válida y no negativa."
        )
        
    precio = validar_precio(precio)
    
    conexion = conectar()

    try:
        cursor = conexion.execute("""
            UPDATE productos
            SET codigo = ?,
                nombre = ?,
                precio = ?,
                unidad_id = ?,
                ubicacion = ?,
                categoria_id = ?,
                stock_minimo = ?,
                descripcion = ?
            WHERE id = ?
              AND activo = 1
        """, (
            codigo,
            nombre,
            precio,
            unidad_id,
            ubicacion,
            categoria_id,
            stock_minimo,
            descripcion,
            id_producto
        ))

        conexion.commit()
        return cursor.rowcount > 0

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()


def desactivar_producto(id_producto):
    conexion = conectar()

    try:
        cursor = conexion.execute("""
            UPDATE productos
            SET activo = 0
            WHERE id = ?
              AND activo = 1
        """, (id_producto,))

        conexion.commit()
        return cursor.rowcount > 0

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()


def activar_producto(id_producto):
    conexion = conectar()

    try:
        cursor = conexion.execute("""
            UPDATE productos
            SET activo = 1
            WHERE id = ?
              AND activo = 0
        """, (id_producto,))

        conexion.commit()
        return cursor.rowcount > 0

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()

def obtener_productos_desactivados():
    conexion = conectar()

    try:
        cursor = conexion.execute("""
            SELECT
                id, codigo, nombre, precio, stock,
                unidad_id, ubicacion, categoria_id,
                proveedor_id, activo, stock_minimo, descripcion
            FROM productos
            WHERE activo = 0
            ORDER BY nombre COLLATE NOCASE
        """)
        return cursor.fetchall()

    finally:
        conexion.close()
        
def registrar_movimiento(
    id_producto,
    tipo,
    cantidad,
    motivo=None,
    fecha_movimiento=None
):
    tipos_validos = {
        "entrada",
        "salida",
        "ajuste_positivo",
        "ajuste_negativo"
    }

    if tipo not in tipos_validos:
        raise ValueError("El tipo de movimiento no es válido.")

    try:
        cantidad = float(cantidad)
    except (TypeError, ValueError):
        raise ValueError("La cantidad debe ser numérica.")

    if not math.isfinite(cantidad) or cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor que cero.")

    from datetime import datetime

    try:
        fecha_validada = datetime.strptime(
            fecha_movimiento, "%Y-%m-%d"
        ).date().isoformat()
    except (TypeError, ValueError):
        raise ValueError("La fecha debe tener el formato AAAA-MM-DD.")

    conexion = conectar()

    try:
        conexion.execute("BEGIN IMMEDIATE")

        cursor = conexion.execute(
            """
            SELECT stock
            FROM productos
            WHERE id = ? AND activo = 1
            """,
            (id_producto,)
        )

        producto = cursor.fetchone()

        if producto is None:
            raise ValueError("El producto no existe o está inactivo.")

        stock_actual = float(producto[0])

        if tipo in {"entrada", "ajuste_positivo"}:
            stock_nuevo = stock_actual + cantidad

        else:
            if cantidad > stock_actual:
                raise ValueError(
                    f"Existencia insuficiente. Stock actual: {stock_actual:g}."
                )

            stock_nuevo = stock_actual - cantidad

        conexion.execute(
            """
            UPDATE productos
            SET stock = ?
            WHERE id = ?
            """,
            (stock_nuevo, id_producto)
        )

        conexion.execute(
            """
            INSERT INTO movimientos_inventario (
                producto_id,
                tipo,
                cantidad,
                stock_resultante,
                motivo,
                fecha_movimiento
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                id_producto,
                tipo,
                cantidad,
                stock_nuevo,
                motivo,
                fecha_validada
            )
        )

        conexion.commit()
        return True

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()
        
def obtener_historial_movimientos(id_producto):
    conexion = conectar()

    try:
        cursor = conexion.execute(
            """
            SELECT
                id,
                tipo,
                cantidad,
                stock_resultante,
                motivo,
                fecha_movimiento,
                fecha
            FROM movimientos_inventario
            WHERE producto_id = ?
            ORDER BY id DESC
            """,
            (id_producto,)
        )

        return cursor.fetchall()

    finally:
        conexion.close()

