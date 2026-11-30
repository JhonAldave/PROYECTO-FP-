from datetime import datetime

from .producto import Producto
from .venta import IGV_TASA, Venta


def agregar_producto(productos, datos):
    codigo = str(datos["codigo"]).strip()

    if buscar_producto(productos, codigo):
        raise ValueError("Ya existe un producto con ese código.")

    producto = Producto(
        codigo,
        datos["nombre"],
        datos["categoria"],
        datos["precio"],
        datos["stock"],
        datos.get("costo", 0.0),
        datos.get("stock_minimo", 5)
    )

    productos.append(producto)
    return producto


def buscar_producto(productos, codigo):
    codigo = str(codigo).strip()

    for producto in productos:
        if producto.codigo == codigo:
            return producto

    return None


def actualizar_producto(productos, codigo, datos):
    producto = buscar_producto(productos, codigo)

    if producto is None:
        raise ValueError("No se encontró el producto.")

    producto_actualizado = Producto(
        codigo,
        datos["nombre"],
        datos["categoria"],
        datos["precio"],
        datos["stock"],
        datos.get("costo", 0.0),
        datos.get("stock_minimo", 5)
    )

    indice = productos.index(producto)
    productos[indice] = producto_actualizado

    return producto_actualizado


def eliminar_producto(productos, codigo):
    producto = buscar_producto(productos, codigo)

    if producto is None:
        raise ValueError("No se encontró el producto.")

    productos.remove(producto)
    return producto


def realizar_venta(productos, ventas, items_carrito):
    if not items_carrito:
        raise ValueError("Agrega al menos un producto al carrito.")

    # Validar stock antes de descontar para no dejar cambios a medias
    productos_por_codigo = {}
    for item in items_carrito:
        codigo = item["codigo"]
        cantidad = int(item["cantidad"])

        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor a cero.")

        producto = buscar_producto(productos, codigo)
        if producto is None:
            raise ValueError(f"No se encontró el producto con código {codigo}.")

        if producto.stock < cantidad:
            raise ValueError(
                f"Stock insuficiente para {producto.nombre} "
                f"(disponible: {producto.stock})."
            )

        productos_por_codigo[codigo] = producto

    items_venta = []
    subtotal = 0.0
    ganancia = 0.0

    for item in items_carrito:
        producto = productos_por_codigo[item["codigo"]]
        cantidad = int(item["cantidad"])

        producto.stock -= cantidad

        subtotal_item = round(producto.precio * cantidad, 2)
        ganancia_item = round(producto.ganancia_unitaria() * cantidad, 2)

        subtotal += subtotal_item
        ganancia += ganancia_item

        items_venta.append({
            "codigo": producto.codigo,
            "nombre": producto.nombre,
            "cantidad": cantidad,
            "precio_unitario": producto.precio,
            "costo_unitario": producto.costo,
            "subtotal": subtotal_item
        })

    subtotal = round(subtotal, 2)
    igv = round(subtotal * IGV_TASA, 2)
    total = round(subtotal + igv, 2)
    ganancia = round(ganancia, 2)

    numero_venta = len(ventas) + 1
    id_venta = f"V-{numero_venta:04d}"
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    venta = Venta(
        id_venta=id_venta,
        fecha=fecha,
        items=items_venta,
        subtotal=subtotal,
        igv=igv,
        total=total,
        ganancia=ganancia
    )

    ventas.append(venta)
    return venta
