import json
from pathlib import Path

from .producto import Producto
from .venta import Venta


# Ubicación de los archivos JSON
ARCHIVO_JSON = Path(__file__).resolve().parent / "productos.json"
ARCHIVO_VENTAS_JSON = Path(__file__).resolve().parent / "ventas.json"


# GUARDAR PRODUCTOS
def guardar_productos(productos):

    try:

        datos = [
            producto.to_dict()
            for producto in productos
        ]

        with open(ARCHIVO_JSON, "w", encoding="utf-8") as archivo:

            json.dump(
                datos,
                archivo,
                indent=4,
                ensure_ascii=False
            )

        return True

    except (OSError, TypeError) as error:

        raise RuntimeError(
            f"No se pudieron guardar los productos: {error}"
        )


# CARGAR PRODUCTOS
def cargar_productos():

    if not ARCHIVO_JSON.exists():
        return []

    try:

        with open(ARCHIVO_JSON, "r", encoding="utf-8") as archivo:

            datos = json.load(archivo)

        if not isinstance(datos, list):
            raise ValueError("El archivo JSON no contiene una lista.")

        productos = []

        codigos = set()

        for elemento in datos:

            producto = Producto.from_dict(elemento)

            codigo = producto.codigo.lower()

            if codigo in codigos:
                raise ValueError("Existen códigos de productos duplicados.")

            codigos.add(codigo)

            productos.append(producto)

        return productos

    except (OSError, json.JSONDecodeError, ValueError, KeyError, TypeError) as error:

        raise RuntimeError(
            f"No se pudieron cargar los productos: {error}"
        )


# GUARDAR VENTAS
def guardar_ventas(ventas):

    try:

        datos = [
            venta.to_dict()
            for venta in ventas
        ]

        with open(ARCHIVO_VENTAS_JSON, "w", encoding="utf-8") as archivo:

            json.dump(
                datos,
                archivo,
                indent=4,
                ensure_ascii=False
            )

        return True

    except (OSError, TypeError) as error:

        raise RuntimeError(
            f"No se pudieron guardar las ventas: {error}"
        )


# CARGAR VENTAS
def cargar_ventas():

    if not ARCHIVO_VENTAS_JSON.exists():
        return []

    try:

        with open(ARCHIVO_VENTAS_JSON, "r", encoding="utf-8") as archivo:

            datos = json.load(archivo)

        if not isinstance(datos, list):
            raise ValueError("El archivo de ventas no contiene una lista.")

        return [
            Venta.from_dict(elemento)
            for elemento in datos
        ]

    except (OSError, json.JSONDecodeError, ValueError, KeyError, TypeError) as error:

        raise RuntimeError(
            f"No se pudieron cargar las ventas: {error}"
        )
