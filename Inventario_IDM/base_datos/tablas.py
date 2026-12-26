
import sqlite3
from .conection import conectar


def crear_tablas():
    conexion = conectar()

    try:
        conexion.executescript("""

            -- =========================================
            -- UNIDADES
            -- =========================================

            CREATE TABLE IF NOT EXISTS unidades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                activa INTEGER NOT NULL DEFAULT 1
                    CHECK (activa IN (0, 1)),

                magnitud TEXT CHECK (
                    magnitud IS NULL OR
                    magnitud IN ('masa', 'volumen', 'conteo')
                ),

                factor_base REAL CHECK (
                    factor_base IS NULL OR factor_base > 0
                ),

                CHECK (
                    (magnitud IS NULL AND factor_base IS NULL)
                    OR
                    (magnitud IS NOT NULL AND factor_base IS NOT NULL)
                )
            );


            -- =========================================
            -- PROVEEDORES
            -- =========================================

            CREATE TABLE IF NOT EXISTS proveedores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                telefono TEXT,
                email TEXT
            );


            -- =========================================
            -- CATEGORÍAS DE INVENTARIO
            -- =========================================

            CREATE TABLE IF NOT EXISTS categorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT,
                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1))
            );

            CREATE UNIQUE INDEX IF NOT EXISTS
                idx_categorias_nombre_unico
            ON categorias(LOWER(TRIM(nombre)));


            -- =========================================
            -- PRODUCTOS
            -- =========================================

            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE,
                nombre TEXT NOT NULL,
                precio REAL,
                stock REAL NOT NULL DEFAULT 0,
                unidad_id INTEGER,
                ubicacion TEXT,
                categoria_id INTEGER,
                proveedor_id INTEGER,

                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1)),

                stock_minimo REAL NOT NULL DEFAULT 0,
                descripcion TEXT,

                FOREIGN KEY (unidad_id)
                    REFERENCES unidades(id),

                FOREIGN KEY (categoria_id)
                    REFERENCES categorias(id),

                FOREIGN KEY (proveedor_id)
                    REFERENCES proveedores(id)
            );

            CREATE INDEX IF NOT EXISTS
                idx_productos_categoria
            ON productos(categoria_id);

            CREATE INDEX IF NOT EXISTS
                idx_productos_proveedor
            ON productos(proveedor_id);


            -- =========================================
            -- MOVIMIENTOS DE INVENTARIO
            -- =========================================

            CREATE TABLE IF NOT EXISTS movimientos_inventario (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL,

                tipo TEXT NOT NULL CHECK (
                    tipo IN (
                        'existencia_inicial',
                        'entrada',
                        'salida',
                        'ajuste_positivo',
                        'ajuste_negativo'
                    )
                ),

                cantidad REAL NOT NULL CHECK (cantidad >= 0),
                stock_resultante REAL NOT NULL,
                motivo TEXT,
                fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                fecha_movimiento TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (producto_id)
                    REFERENCES productos(id)
            );

            CREATE INDEX IF NOT EXISTS
                idx_movimientos_producto
            ON movimientos_inventario(producto_id);

            CREATE INDEX IF NOT EXISTS
                idx_movimientos_fecha
            ON movimientos_inventario(fecha_movimiento);


            -- =========================================
            -- PRODUCTOS CRÍTICOS
            -- =========================================

            CREATE TABLE IF NOT EXISTS productos_criticos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL UNIQUE,

                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1)),

                fecha_creacion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (producto_id)
                    REFERENCES productos(id)
            );


            -- =========================================
            -- ALERTAS DE INVENTARIO
            -- =========================================

            CREATE TABLE IF NOT EXISTS alertas_inventario (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL,
                stock_detectado REAL NOT NULL,
                stock_minimo REAL NOT NULL,
                fecha_deteccion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                fecha_notificacion TEXT,

                estado TEXT NOT NULL DEFAULT 'pendiente'
                    CHECK (
                        estado IN (
                            'pendiente',
                            'notificada',
                            'resuelta'
                        )
                    ),

                FOREIGN KEY (producto_id)
                    REFERENCES productos(id)
            );

            CREATE INDEX IF NOT EXISTS
                idx_alertas_estado
            ON alertas_inventario(estado);

            CREATE INDEX IF NOT EXISTS
                idx_alertas_producto
            ON alertas_inventario(producto_id);


            -- =========================================
            -- CATEGORÍAS DE RECETAS
            -- =========================================

            CREATE TABLE IF NOT EXISTS categorias_recetas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT,

                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1))
            );

            CREATE UNIQUE INDEX IF NOT EXISTS
                idx_categorias_recetas_nombre
            ON categorias_recetas(LOWER(TRIM(nombre)));


            -- =========================================
            -- GRUPOS DE PRESENTACIONES
            -- Ejemplo: Frías, Calientes
            -- =========================================

            CREATE TABLE IF NOT EXISTS grupos_presentaciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,

                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1))
            );

            CREATE UNIQUE INDEX IF NOT EXISTS
                idx_grupos_presentaciones_nombre
            ON grupos_presentaciones(LOWER(TRIM(nombre)));


            -- =========================================
            -- PRESENTACIONES
            -- Ejemplo: Chico, Mediano, Grande
            -- =========================================

            CREATE TABLE IF NOT EXISTS presentaciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                grupo_id INTEGER NOT NULL,
                nombre TEXT NOT NULL,

                capacidad REAL CHECK (
                    capacidad IS NULL OR capacidad > 0
                ),

                unidad_capacidad_id INTEGER,

                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1)),

                FOREIGN KEY (grupo_id)
                    REFERENCES grupos_presentaciones(id),

                FOREIGN KEY (unidad_capacidad_id)
                    REFERENCES unidades(id),

                CHECK (
                    (capacidad IS NULL AND unidad_capacidad_id IS NULL)
                    OR
                    (capacidad IS NOT NULL AND unidad_capacidad_id IS NOT NULL)
                )
            );

            CREATE UNIQUE INDEX IF NOT EXISTS
                idx_presentaciones_grupo_nombre
            ON presentaciones(grupo_id, LOWER(TRIM(nombre)));

            CREATE INDEX IF NOT EXISTS
                idx_presentaciones_grupo
            ON presentaciones(grupo_id);


            -- =========================================
            -- RECETAS
            -- Ejemplo: Latte, Capuccino, Frappe
            -- =========================================

            CREATE TABLE IF NOT EXISTS recetas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT,
                categoria_id INTEGER,

                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1)),

                fecha_creacion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (categoria_id)
                    REFERENCES categorias_recetas(id)
            );

            CREATE INDEX IF NOT EXISTS
                idx_recetas_categoria
            ON recetas(categoria_id);

            CREATE INDEX IF NOT EXISTS
                idx_recetas_nombre
            ON recetas(nombre);


            -- =========================================
            -- PRESENTACIONES DISPONIBLES POR RECETA
            -- =========================================

            CREATE TABLE IF NOT EXISTS recetas_presentaciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                receta_id INTEGER NOT NULL,
                presentacion_id INTEGER NOT NULL,

                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1)),

                FOREIGN KEY (receta_id)
                    REFERENCES recetas(id),

                FOREIGN KEY (presentacion_id)
                    REFERENCES presentaciones(id),

                UNIQUE (receta_id, presentacion_id)
            );

            CREATE INDEX IF NOT EXISTS
                idx_recetas_presentaciones_receta
            ON recetas_presentaciones(receta_id);


            -- =========================================
            -- INGREDIENTES DE CADA PRESENTACIÓN
            -- =========================================

            CREATE TABLE IF NOT EXISTS recetas_ingredientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                receta_presentacion_id INTEGER NOT NULL,
                producto_id INTEGER NOT NULL,

                cantidad REAL NOT NULL
                    CHECK (cantidad > 0),

                unidad_id INTEGER NOT NULL,

                FOREIGN KEY (receta_presentacion_id)
                    REFERENCES recetas_presentaciones(id),

                FOREIGN KEY (producto_id)
                    REFERENCES productos(id),

                FOREIGN KEY (unidad_id)
                    REFERENCES unidades(id),

                -- Un producto aparece una sola vez
                -- dentro de cada presentación de receta.
                UNIQUE (receta_presentacion_id, producto_id)
            );

            CREATE INDEX IF NOT EXISTS
                idx_recetas_ingredientes_producto
            ON recetas_ingredientes(producto_id);

            CREATE INDEX IF NOT EXISTS
                idx_recetas_ingredientes_unidad
            ON recetas_ingredientes(unidad_id);


            -- =========================================
            -- VALIDACIÓN DE INGREDIENTES
            -- =========================================

            CREATE TRIGGER IF NOT EXISTS
                trg_validar_ingrediente_insert

            BEFORE INSERT ON recetas_ingredientes

            BEGIN

                SELECT CASE
                    WHEN NOT EXISTS (
                        SELECT 1
                        FROM productos p
                        WHERE p.id = NEW.producto_id
                          AND p.activo = 1
                          AND p.unidad_id IS NOT NULL
                    )
                    THEN RAISE(
                        ABORT,
                        'El ingrediente debe ser un producto activo con unidad de inventario.'
                    )
                END;

                SELECT CASE
                    WHEN NOT EXISTS (
                        SELECT 1
                        FROM productos p

                        JOIN unidades ui
                            ON ui.id = p.unidad_id

                        JOIN unidades ur
                            ON ur.id = NEW.unidad_id

                        WHERE p.id = NEW.producto_id

                          AND (
                              p.unidad_id = NEW.unidad_id

                              OR (
                                  ui.magnitud IS NOT NULL
                                  AND ur.magnitud IS NOT NULL
                                  AND ui.magnitud = ur.magnitud
                                  AND ui.factor_base IS NOT NULL
                                  AND ur.factor_base IS NOT NULL
                              )
                          )
                    )
                    THEN RAISE(
                        ABORT,
                        'Las unidades del ingrediente y del inventario no son compatibles.'
                    )
                END;

            END;


            CREATE TRIGGER IF NOT EXISTS
                trg_validar_ingrediente_update

            BEFORE UPDATE OF producto_id, unidad_id
            ON recetas_ingredientes

            BEGIN

                SELECT CASE
                    WHEN NOT EXISTS (
                        SELECT 1
                        FROM productos p
                        WHERE p.id = NEW.producto_id
                          AND p.activo = 1
                          AND p.unidad_id IS NOT NULL
                    )
                    THEN RAISE(
                        ABORT,
                        'El ingrediente debe ser un producto activo con unidad de inventario.'
                    )
                END;

                SELECT CASE
                    WHEN NOT EXISTS (
                        SELECT 1
                        FROM productos p

                        JOIN unidades ui
                            ON ui.id = p.unidad_id

                        JOIN unidades ur
                            ON ur.id = NEW.unidad_id

                        WHERE p.id = NEW.producto_id

                          AND (
                              p.unidad_id = NEW.unidad_id

                              OR (
                                  ui.magnitud IS NOT NULL
                                  AND ur.magnitud IS NOT NULL
                                  AND ui.magnitud = ur.magnitud
                                  AND ui.factor_base IS NOT NULL
                                  AND ur.factor_base IS NOT NULL
                              )
                          )
                    )
                    THEN RAISE(
                        ABORT,
                        'Las unidades del ingrediente y del inventario no son compatibles.'
                    )
                END;

            END;


            -- =========================================
            -- VALIDAR CAMBIOS DE UNIDAD EN PRODUCTOS
            -- =========================================

            CREATE TRIGGER IF NOT EXISTS
                trg_validar_cambio_unidad_producto

            BEFORE UPDATE OF unidad_id ON productos

            WHEN EXISTS (
                SELECT 1
                FROM recetas_ingredientes ri

                JOIN unidades ur
                    ON ur.id = ri.unidad_id

                LEFT JOIN unidades ui
                    ON ui.id = NEW.unidad_id

                WHERE ri.producto_id = OLD.id

                  AND (
                      NEW.unidad_id IS NULL

                      OR (
                          ri.unidad_id <> NEW.unidad_id

                          AND (
                              ui.id IS NULL
                              OR ui.magnitud IS NULL
                              OR ur.magnitud IS NULL
                              OR ui.magnitud <> ur.magnitud
                              OR ui.factor_base IS NULL
                              OR ur.factor_base IS NULL
                          )
                      )
                  )
            )

            BEGIN
                SELECT RAISE(
                    ABORT,
                    'El cambio de unidad rompe la compatibilidad de una o más recetas.'
                );
            END;


            -- =========================================
            -- VALIDAR CAPACIDAD DE PRESENTACIONES
            -- =========================================

            CREATE TRIGGER IF NOT EXISTS
                trg_validar_capacidad_presentacion

            BEFORE INSERT ON presentaciones

            WHEN NEW.capacidad IS NOT NULL

            BEGIN

                SELECT CASE
                    WHEN NOT EXISTS (
                        SELECT 1
                        FROM unidades u
                        WHERE u.id = NEW.unidad_capacidad_id
                          AND u.magnitud = 'volumen'
                    )
                    THEN RAISE(
                        ABORT,
                        'La capacidad de una presentación debe utilizar una unidad de volumen.'
                    )
                END;

            END;


            CREATE TRIGGER IF NOT EXISTS
                trg_validar_capacidad_presentacion_update

            BEFORE UPDATE OF capacidad, unidad_capacidad_id
            ON presentaciones

            WHEN NEW.capacidad IS NOT NULL

            BEGIN

                SELECT CASE
                    WHEN NOT EXISTS (
                        SELECT 1
                        FROM unidades u
                        WHERE u.id = NEW.unidad_capacidad_id
                          AND u.magnitud = 'volumen'
                    )
                    THEN RAISE(
                        ABORT,
                        'La capacidad de una presentación debe utilizar una unidad de volumen.'
                    )
                END;

            END;

        """)


        # =============================================
        # UNIDADES PRECONFIGURADAS
        # =============================================

        unidades_iniciales = [
            ("ml", "volumen", 1),
            ("L", "volumen", 1000),
            ("fl oz", "volumen", 29.5735),

            ("g", "masa", 1),
            ("kg", "masa", 1000),

            ("pza", "conteo", 1)
        ]

        conexion.executemany("""
            INSERT OR IGNORE INTO unidades (
                nombre,
                magnitud,
                factor_base
            )
            VALUES (?, ?, ?)
        """, unidades_iniciales)


        # =============================================
        # GRUPOS PRECONFIGURADOS
        # =============================================

        grupos_iniciales = [
            ("Frías",),
            ("Calientes",)
        ]

        conexion.executemany("""
            INSERT OR IGNORE INTO grupos_presentaciones (
                nombre
            )
            VALUES (?)
        """, grupos_iniciales)


        # =============================================
        # PRESENTACIONES PRECONFIGURADAS
        # =============================================

        presentaciones_iniciales = [
            ("Frías", "Chico"),
            ("Frías", "Mediano"),
            ("Frías", "Grande"),

            ("Calientes", "Chico"),
            ("Calientes", "Mediano"),
            ("Calientes", "Grande")
        ]

        conexion.executemany("""
            INSERT OR IGNORE INTO presentaciones (
                grupo_id,
                nombre
            )
            SELECT id, ?
            FROM grupos_presentaciones
            WHERE nombre = ?
        """, [
            (nombre, grupo)
            for grupo, nombre in presentaciones_iniciales
        ])


        # =============================================
        # VALIDACIÓN FINAL
        # =============================================

        errores_fk = conexion.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if errores_fk:
            raise sqlite3.IntegrityError(
                f"Errores de claves foráneas: {errores_fk}"
            )

        conexion.commit()

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()
