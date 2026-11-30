class Producto:

    def __init__(
        self,
        codigo,
        nombre,
        categoria,
        precio,
        stock,
        costo=0.0,
        stock_minimo=5
    ):

        self.codigo = str(codigo).strip()
        self.nombre = str(nombre).strip()
        self.categoria = str(categoria).strip()
        self.precio = float(precio)
        self.stock = int(stock)
        self.costo = float(costo)
        self.stock_minimo = int(stock_minimo)

        self.validar()

    def validar(self):

        if not self.codigo:
            raise ValueError("El código es obligatorio.")

        if not self.nombre:
            raise ValueError("El nombre es obligatorio.")

        if not self.categoria:
            raise ValueError("La categoría es obligatoria.")

        if self.precio < 0:
            raise ValueError("El precio no puede ser negativo.")

        if self.costo < 0:
            raise ValueError("El costo no puede ser negativo.")

        if self.stock < 0:
            raise ValueError("El stock no puede ser negativo.")

        if self.stock_minimo < 0:
            raise ValueError("El stock mínimo no puede ser negativo.")

    def tiene_stock_bajo(self):
        return self.stock <= self.stock_minimo

    def ganancia_unitaria(self):
        return self.precio - self.costo

    def margen_ganancia(self):
        if self.precio <= 0:
            return 0.0
        return ((self.precio - self.costo) / self.precio) * 100

    def to_dict(self):

        return {
            "codigo": self.codigo,
            "nombre": self.nombre,
            "categoria": self.categoria,
            "precio": self.precio,
            "costo": self.costo,
            "stock": self.stock,
            "stock_minimo": self.stock_minimo
        }

    @classmethod
    def from_dict(cls, datos):

        return cls(
            datos["codigo"],
            datos["nombre"],
            datos["categoria"],
            datos["precio"],
            datos["stock"],
            datos.get("costo", 0.0),
            datos.get("stock_minimo", 5)
        )
