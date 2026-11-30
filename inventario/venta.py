IGV_TASA = 0.18


class Venta:

    def __init__(
        self,
        id_venta,
        fecha,
        items,
        subtotal,
        igv,
        total,
        ganancia=0.0
    ):
        self.id_venta = str(id_venta).strip()
        self.fecha = str(fecha).strip()
        self.items = list(items)
        self.subtotal = float(subtotal)
        self.igv = float(igv)
        self.total = float(total)
        self.ganancia = float(ganancia)

    def to_dict(self):
        return {
            "id_venta": self.id_venta,
            "fecha": self.fecha,
            "items": self.items,
            "subtotal": self.subtotal,
            "igv": self.igv,
            "total": self.total,
            "ganancia": self.ganancia
        }

    @classmethod
    def from_dict(cls, datos):
        return cls(
            datos["id_venta"],
            datos["fecha"],
            datos["items"],
            datos["subtotal"],
            datos["igv"],
            datos["total"],
            datos.get("ganancia", 0.0)
        )
