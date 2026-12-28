"""
DAO del módulo de recetas.

Responsabilidades:
- Persistencia de recetas, presentaciones e ingredientes.
- Consultas para construir el catálogo y el detalle de una receta.
- Transacciones SQLite e integridad referencial.

Las validaciones de negocio y las conversiones de unidades pertenecen al
controlador y al módulo conversiones_unidades.py, respectivamente.

Estructura esperada para presentaciones:
[
    {
        "presentacion_id": 1,
        "ingredientes": [
            {
                "producto_id": 10,
                "cantidad": 18.0,
                "unidad_id": 2
            }
        ]
    }
]
"""

import math

from base_datos.conection import conectar


# =========================================================
# VALIDACIONES Y NORMALIZACIÓN
# =========================================================

def _obtener_conexion():
    # conectar() configura row_factory y PRAGMA foreign_keys.
    return conectar()


def _validar_id(valor, nombre="ID"):
    if isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0:
        raise ValueError(f"{nombre} debe ser un entero positivo.")


def _validar_estado(valor, nombre="estado", permitir_none=False):
    if valor is None and permitir_none:
        return None

    if isinstance(valor, bool):
        return int(valor)

    if isinstance(valor, int) and valor in (0, 1):
        return valor

    raise ValueError(f"{nombre} debe ser 1 o 0.")


def _validar_categoria_id(categoria_id):
    if categoria_id is not None:
        _validar_id(categoria_id, "categoria_id")


def _normalizar_ingredientes(ingredientes):
    if ingredientes is None:
        ingredientes = []

    if not isinstance(ingredientes, (list, tuple)):
        raise ValueError("Los ingredientes deben proporcionarse en una lista.")

    normalizados = []
    productos_vistos = set()

    for ingrediente in ingredientes:
        if not isinstance(ingrediente, dict):
            raise ValueError("Cada ingrediente debe ser un diccionario.")

        producto_id = ingrediente.get("producto_id")
        unidad_id = ingrediente.get("unidad_id")
        cantidad = ingrediente.get("cantidad")

        _validar_id(producto_id, "producto_id")
        _validar_id(unidad_id, "unidad_id")

        if isinstance(cantidad, bool):
            raise ValueError("La cantidad debe ser numérica.")

        try:
            cantidad = float(cantidad)
        except (TypeError, ValueError):
            raise ValueError("La cantidad debe ser numérica.")

        if not math.isfinite(cantidad) or cantidad <= 0:
            raise ValueError("La cantidad debe ser un número finito mayor que cero.")

        if producto_id in productos_vistos:
            raise ValueError(
                "Un producto no puede repetirse dentro de una presentación."
            )

        productos_vistos.add(producto_id)
        normalizados.append((producto_id, cantidad, unidad_id))

    return normalizados


def _normalizar_presentaciones(presentaciones):
    if not isinstance(presentaciones, (list, tuple)) or not presentaciones:
        raise ValueError("La receta debe tener al menos una presentación.")

    resultado = []
    presentaciones_vistas = set()

    for presentacion in presentaciones:
        if not isinstance(presentacion, dict):
            raise ValueError("Cada presentación debe ser un diccionario.")

        presentacion_id = presentacion.get("presentacion_id")
        _validar_id(presentacion_id, "presentacion_id")

        if presentacion_id in presentaciones_vistas:
            raise ValueError("La presentación está repetida en la receta.")

        presentaciones_vistas.add(presentacion_id)

        resultado.append({
            "presentacion_id": presentacion_id,
            "ingredientes": _normalizar_ingredientes(
                presentacion.get("ingredientes", [])
            )
        })

    return resultado


def _validar_nombre(nombre):
    if not isinstance(nombre, str) or not nombre.strip():
        raise ValueError("El nombre de la receta es obligatorio.")

    return nombre.strip()


# =========================================================
# CREAR RECETA
# =========================================================

def crear_receta(nombre, descripcion=None, categoria_id=None,
                 presentaciones=None):
    nombre = _validar_nombre(nombre)
    _validar_categoria_id(categoria_id)
    presentaciones = _normalizar_presentaciones(presentaciones)

    conexion = _obtener_conexion()

    try:
        cursor = conexion.execute(
            """
            INSERT INTO recetas (nombre, descripcion, categoria_id)
            VALUES (?, ?, ?)
            """,
            (nombre, descripcion, categoria_id)
        )

        receta_id = cursor.lastrowid

        for presentacion in presentaciones:
            cursor = conexion.execute(
                """
                INSERT INTO recetas_presentaciones (
                    receta_id, presentacion_id
                )
                VALUES (?, ?)
                """,
                (receta_id, presentacion["presentacion_id"])
            )

            receta_presentacion_id = cursor.lastrowid

            if presentacion["ingredientes"]:
                conexion.executemany(
                    """
                    INSERT INTO recetas_ingredientes (
                        receta_presentacion_id,
                        producto_id,
                        cantidad,
                        unidad_id
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    [
                        (
                            receta_presentacion_id,
                            producto_id,
                            cantidad,
                            unidad_id
                        )
                        for producto_id, cantidad, unidad_id
                        in presentacion["ingredientes"]
                    ]
                )

        conexion.commit()
        return receta_id

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()


# =========================================================
# EDITAR RECETA
# =========================================================

def editar_receta(receta_id, nombre, descripcion=None,
                  categoria_id=None, presentaciones=None):
    _validar_id(receta_id, "receta_id")
    nombre = _validar_nombre(nombre)
    _validar_categoria_id(categoria_id)
    presentaciones = _normalizar_presentaciones(presentaciones)

    conexion = _obtener_conexion()

    try:
        cursor = conexion.execute(
            """
            UPDATE recetas
            SET nombre = ?,
                descripcion = ?,
                categoria_id = ?
            WHERE id = ?
            """,
            (nombre, descripcion, categoria_id, receta_id)
        )

        if cursor.rowcount == 0:
            raise ValueError("La receta indicada no existe.")

        existentes = {
            fila["presentacion_id"]: fila["id"]
            for fila in conexion.execute(
                """
                SELECT id, presentacion_id
                FROM recetas_presentaciones
                WHERE receta_id = ?
                """,
                (receta_id,)
            ).fetchall()
        }

        solicitadas = {
            item["presentacion_id"]: item
            for item in presentaciones
        }

        # Eliminar presentaciones que ya no forman parte de la receta.
        retiradas = [
            relacion_id
            for presentacion_id, relacion_id in existentes.items()
            if presentacion_id not in solicitadas
        ]

        if retiradas:
            marcadores = ",".join("?" for _ in retiradas)

            conexion.execute(
                f"""
                DELETE FROM recetas_ingredientes
                WHERE receta_presentacion_id IN ({marcadores})
                """,
                retiradas
            )

            conexion.execute(
                f"""
                DELETE FROM recetas_presentaciones
                WHERE id IN ({marcadores})
                """,
                retiradas
            )

        # Crear o sincronizar las presentaciones solicitadas.
        for presentacion_id, item in solicitadas.items():
            if presentacion_id in existentes:
                relacion_id = existentes[presentacion_id]
            else:
                cursor = conexion.execute(
                    """
                    INSERT INTO recetas_presentaciones (
                        receta_id, presentacion_id
                    )
                    VALUES (?, ?)
                    """,
                    (receta_id, presentacion_id)
                )
                relacion_id = cursor.lastrowid

            ingredientes_existentes = {
                fila["producto_id"]: fila["id"]
                for fila in conexion.execute(
                    """
                    SELECT id, producto_id
                    FROM recetas_ingredientes
                    WHERE receta_presentacion_id = ?
                    """,
                    (relacion_id,)
                ).fetchall()
            }

            ingredientes_solicitados = {
                producto_id: (cantidad, unidad_id)
                for producto_id, cantidad, unidad_id
                in item["ingredientes"]
            }

            # Eliminar ingredientes retirados.
            ingredientes_retirados = [
                ingrediente_id
                for producto_id, ingrediente_id
                in ingredientes_existentes.items()
                if producto_id not in ingredientes_solicitados
            ]

            if ingredientes_retirados:
                marcadores = ",".join("?" for _ in ingredientes_retirados)
                conexion.execute(
                    f"""
                    DELETE FROM recetas_ingredientes
                    WHERE id IN ({marcadores})
                    """,
                    ingredientes_retirados
                )

            # Actualizar ingredientes existentes e insertar los nuevos.
            for producto_id, (cantidad, unidad_id) in ingredientes_solicitados.items():
                if producto_id in ingredientes_existentes:
                    conexion.execute(
                        """
                        UPDATE recetas_ingredientes
                        SET cantidad = ?, unidad_id = ?
                        WHERE id = ?
                        """,
                        (
                            cantidad,
                            unidad_id,
                            ingredientes_existentes[producto_id]
                        )
                    )
                else:
                    conexion.execute(
                        """
                        INSERT INTO recetas_ingredientes (
                            receta_presentacion_id,
                            producto_id,
                            cantidad,
                            unidad_id
                        )
                        VALUES (?, ?, ?, ?)
                        """,
                        (relacion_id, producto_id, cantidad, unidad_id)
                    )

        conexion.commit()
        return True

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()


# =========================================================
# ELIMINAR RECETA
# =========================================================

def eliminar_receta(receta_id):
    _validar_id(receta_id, "receta_id")
    conexion = _obtener_conexion()

    try:
        existe = conexion.execute(
            "SELECT 1 FROM recetas WHERE id = ?",
            (receta_id,)
        ).fetchone()

        if existe is None:
            raise ValueError("La receta indicada no existe.")

        conexion.execute(
            """
            DELETE FROM recetas_ingredientes
            WHERE receta_presentacion_id IN (
                SELECT id
                FROM recetas_presentaciones
                WHERE receta_id = ?
            )
            """,
            (receta_id,)
        )

        conexion.execute(
            "DELETE FROM recetas_presentaciones WHERE receta_id = ?",
            (receta_id,)
        )

        conexion.execute(
            "DELETE FROM recetas WHERE id = ?",
            (receta_id,)
        )

        conexion.commit()
        return True

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()


# =========================================================
# ACTIVAR / DESACTIVAR RECETA
# =========================================================

def cambiar_estado_receta(receta_id, activo):
    _validar_id(receta_id, "receta_id")
    activo = _validar_estado(activo)

    conexion = _obtener_conexion()

    try:
        cursor = conexion.execute(
            """
            UPDATE recetas
            SET activo = ?
            WHERE id = ?
            """,
            (activo, receta_id)
        )

        if cursor.rowcount == 0:
            raise ValueError("La receta indicada no existe.")

        conexion.commit()
        return True

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()


# =========================================================
# LISTAR RECETAS
# =========================================================

def listar_recetas(busqueda=None, categoria_id=None, activo=1):
    _validar_categoria_id(categoria_id)
    activo = _validar_estado(activo, permitir_none=True)

    consulta = """
        SELECT
            r.id,
            r.nombre,
            r.descripcion,
            r.categoria_id,
            cr.nombre AS categoria,
            r.activo,
            r.fecha_creacion,

            (
                SELECT COUNT(*)
                FROM recetas_presentaciones rp
                WHERE rp.receta_id = r.id
            ) AS total_presentaciones

        FROM recetas r

        LEFT JOIN categorias_recetas cr
            ON cr.id = r.categoria_id

        WHERE 1 = 1
    """

    parametros = []

    if activo is not None:
        consulta += " AND r.activo = ?"
        parametros.append(activo)

    if categoria_id is not None:
        consulta += " AND r.categoria_id = ?"
        parametros.append(categoria_id)

    if busqueda is not None and str(busqueda).strip():
        consulta += " AND r.nombre LIKE ?"
        parametros.append(f"%{str(busqueda).strip()}%")

    consulta += " ORDER BY r.nombre COLLATE NOCASE"

    conexion = _obtener_conexion()

    try:
        return [
            dict(fila)
            for fila in conexion.execute(consulta, parametros).fetchall()
        ]

    finally:
        conexion.close()


# =========================================================
# OBTENER RECETA COMPLETA
# =========================================================

def obtener_receta(receta_id):
    _validar_id(receta_id, "receta_id")
    conexion = _obtener_conexion()

    try:
        filas = conexion.execute(
            """
            SELECT
                r.id AS receta_id,
                r.nombre AS receta_nombre,
                r.descripcion AS receta_descripcion,
                r.categoria_id,
                cr.nombre AS categoria,
                r.activo AS receta_activo,
                r.fecha_creacion,

                rp.id AS receta_presentacion_id,
                rp.activo AS receta_presentacion_activo,

                p.id AS presentacion_id,
                p.nombre AS presentacion,
                p.grupo_id,
                gp.nombre AS grupo,
                p.capacidad,
                p.unidad_capacidad_id,
                uc.nombre AS unidad_capacidad,

                ri.id AS ingrediente_id,
                ri.producto_id,
                pr.codigo,
                pr.nombre AS producto,
                ri.cantidad,
                ri.unidad_id,
                u.nombre AS unidad,
                pr.precio,
                pr.unidad_id AS unidad_inventario_id,
                ui.nombre AS unidad_inventario

            FROM recetas r
            LEFT JOIN categorias_recetas cr
                ON cr.id = r.categoria_id
            LEFT JOIN recetas_presentaciones rp
                ON rp.receta_id = r.id
            LEFT JOIN presentaciones p
                ON p.id = rp.presentacion_id
            LEFT JOIN grupos_presentaciones gp
                ON gp.id = p.grupo_id
            LEFT JOIN unidades uc
                ON uc.id = p.unidad_capacidad_id
            LEFT JOIN recetas_ingredientes ri
                ON ri.receta_presentacion_id = rp.id
            LEFT JOIN productos pr
                ON pr.id = ri.producto_id
            LEFT JOIN unidades u
                ON u.id = ri.unidad_id
            LEFT JOIN unidades ui
                ON ui.id = pr.unidad_id
            WHERE r.id = ?
            ORDER BY
                gp.nombre COLLATE NOCASE,
                p.nombre COLLATE NOCASE,
                pr.nombre COLLATE NOCASE
            """,
            (receta_id,)
        ).fetchall()

        if not filas:
            return None

        primera = filas[0]
        receta = {
            "id": primera["receta_id"],
            "nombre": primera["receta_nombre"],
            "descripcion": primera["receta_descripcion"],
            "categoria_id": primera["categoria_id"],
            "categoria": primera["categoria"],
            "activo": primera["receta_activo"],
            "fecha_creacion": primera["fecha_creacion"]
        }

        presentaciones_por_id = {}

        for fila in filas:
            relacion_id = fila["receta_presentacion_id"]

            if relacion_id is None:
                continue

            if relacion_id not in presentaciones_por_id:
                presentaciones_por_id[relacion_id] = {
                    "receta_presentacion_id": relacion_id,
                    "presentacion_id": fila["presentacion_id"],
                    "presentacion": fila["presentacion"],
                    "grupo_id": fila["grupo_id"],
                    "grupo": fila["grupo"],
                    "capacidad": fila["capacidad"],
                    "unidad_capacidad_id": fila["unidad_capacidad_id"],
                    "unidad_capacidad": fila["unidad_capacidad"],
                    "activo": fila["receta_presentacion_activo"],
                    "ingredientes": []
                }

            if fila["ingrediente_id"] is not None:
                presentaciones_por_id[relacion_id]["ingredientes"].append({
                    "id": fila["ingrediente_id"],
                    "producto_id": fila["producto_id"],
                    "codigo": fila["codigo"],
                    "producto": fila["producto"],
                    "cantidad": fila["cantidad"],
                    "unidad_id": fila["unidad_id"],
                    "unidad": fila["unidad"],
                    "precio": fila["precio"],
                    "unidad_inventario_id": fila["unidad_inventario_id"],
                    "unidad_inventario": fila["unidad_inventario"]
                })

        return {
            "receta": receta,
            "presentaciones": list(presentaciones_por_id.values())
        }

    finally:
        conexion.close()


# =========================================================
# CATEGORÍAS DE RECETAS
# =========================================================

def listar_categorias_recetas(activo=1):
    activo = _validar_estado(activo, permitir_none=True)

    consulta = """
        SELECT id, nombre, descripcion, activo
        FROM categorias_recetas
    """
    parametros = []

    if activo is not None:
        consulta += " WHERE activo = ?"
        parametros.append(activo)

    consulta += " ORDER BY nombre COLLATE NOCASE"

    conexion = _obtener_conexion()

    try:
        return [
            dict(fila)
            for fila in conexion.execute(consulta, parametros).fetchall()
        ]

    finally:
        conexion.close()


# =========================================================
# GRUPOS DE PRESENTACIONES
# =========================================================

def listar_grupos_presentaciones(activo=1):
    activo = _validar_estado(activo, permitir_none=True)

    consulta = """
        SELECT id, nombre, activo
        FROM grupos_presentaciones
    """
    parametros = []

    if activo is not None:
        consulta += " WHERE activo = ?"
        parametros.append(activo)

    consulta += " ORDER BY nombre COLLATE NOCASE"

    conexion = _obtener_conexion()

    try:
        return [
            dict(fila)
            for fila in conexion.execute(consulta, parametros).fetchall()
        ]

    finally:
        conexion.close()


# =========================================================
# PRESENTACIONES
# =========================================================

def listar_presentaciones(grupo_id=None, activo=1):
    if grupo_id is not None:
        _validar_id(grupo_id, "grupo_id")

    activo = _validar_estado(activo, permitir_none=True)

    consulta = """
        SELECT
            p.id,
            p.grupo_id,
            gp.nombre AS grupo,
            p.nombre,
            p.capacidad,
            p.unidad_capacidad_id,
            u.nombre AS unidad_capacidad,
            p.activo
        FROM presentaciones p
        JOIN grupos_presentaciones gp
            ON gp.id = p.grupo_id
        LEFT JOIN unidades u
            ON u.id = p.unidad_capacidad_id
        WHERE 1 = 1
    """

    parametros = []

    if grupo_id is not None:
        consulta += " AND p.grupo_id = ?"
        parametros.append(grupo_id)

    if activo is not None:
        consulta += " AND p.activo = ?"
        parametros.append(activo)

    consulta += """
        ORDER BY
            gp.nombre COLLATE NOCASE,
            p.nombre COLLATE NOCASE
    """

    conexion = _obtener_conexion()

    try:
        return [
            dict(fila)
            for fila in conexion.execute(consulta, parametros).fetchall()
        ]

    finally:
        conexion.close()


# =========================================================
# PRODUCTOS DISPONIBLES COMO INGREDIENTES
# =========================================================

def listar_productos_ingredientes(busqueda=None):
    consulta = """
        SELECT
            p.id,
            p.codigo,
            p.nombre,
            p.precio,
            p.unidad_id,
            u.nombre AS unidad,
            u.magnitud,
            u.factor_base
        FROM productos p
        JOIN unidades u
            ON u.id = p.unidad_id
        WHERE p.activo = 1
    """

    parametros = []

    if busqueda is not None and str(busqueda).strip():
        termino = f"%{str(busqueda).strip()}%"
        consulta += """
            AND (
                p.nombre LIKE ?
                OR p.codigo LIKE ?
            )
        """
        parametros.extend((termino, termino))

    consulta += " ORDER BY p.nombre COLLATE NOCASE"

    conexion = _obtener_conexion()

    try:
        return [
            dict(fila)
            for fila in conexion.execute(consulta, parametros).fetchall()
        ]

    finally:
        conexion.close()
