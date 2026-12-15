from django.db import transaction

from .models import Comic, Reserva


class ReservaError(Exception):
    def __init__(self, message, field="cantidad"):
        super().__init__(message)
        self.field = field


@transaction.atomic
def crear_reserva(*, usuario, comic, rut, cantidad, nombre=None, correo=None):
    comic_actualizado = Comic.objects.select_for_update().filter(pk=comic.pk).first()
    if comic_actualizado is None:
        raise ReservaError("El cómic seleccionado ya no existe.", field=None)
    if not comic_actualizado.disponible_venta:
        raise ReservaError("Este cómic ya no está disponible.", field=None)
    if comic_actualizado.stock <= 0:
        raise ReservaError("Este cómic está agotado.")
    if cantidad > comic_actualizado.stock:
        raise ReservaError(
            f"Solo quedan {comic_actualizado.stock} ejemplar(es) disponibles."
        )

    reserva = Reserva.objects.create(
        usuario=usuario,
        comic=comic_actualizado,
        nombre=usuario.first_name if nombre is None else nombre,
        correo=usuario.email if correo is None else correo,
        rut=rut,
        cantidad=cantidad,
    )
    comic_actualizado.stock -= cantidad
    comic_actualizado.save(update_fields=["stock"])
    return reserva
