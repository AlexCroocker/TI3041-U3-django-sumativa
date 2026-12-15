from rest_framework import serializers

from .forms import ReservaForm
from .models import Comic, Editorial, Reserva
from .services import ReservaError, crear_reserva


class EditorialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Editorial
        fields = ["id", "nombre"]


class ComicSerializer(serializers.ModelSerializer):
    editorial_nombre = serializers.CharField(source="editorial.nombre", read_only=True)
    agotado = serializers.SerializerMethodField()
    portada = serializers.ImageField(read_only=True)

    class Meta:
        model = Comic
        fields = [
            "id",
            "titulo",
            "editorial_nombre",
            "precio",
            "stock",
            "agotado",
            "portada",
        ]

    def get_agotado(self, comic):
        return comic.stock == 0


class StaffComicSerializer(serializers.ModelSerializer):
    editorial_nombre = serializers.CharField(source="editorial.nombre", read_only=True)
    agotado = serializers.SerializerMethodField()
    portada = serializers.ImageField(read_only=True)

    class Meta:
        model = Comic
        fields = [
            "id",
            "titulo",
            "editorial_nombre",
            "precio",
            "stock",
            "agotado",
            "portada",
            "disponible_venta",
        ]
        read_only_fields = ["id", "titulo", "editorial_nombre", "agotado", "portada"]

    def get_agotado(self, comic):
        return comic.stock == 0


class ReservaSerializer(serializers.ModelSerializer):
    usuario = serializers.PrimaryKeyRelatedField(read_only=True)
    comic = serializers.PrimaryKeyRelatedField(queryset=Comic.objects.all())
    nombre = serializers.CharField(max_length=100, required=False)
    correo = serializers.EmailField(required=False)
    rut = serializers.CharField(max_length=12)
    cantidad = serializers.IntegerField()

    class Meta:
        model = Reserva
        fields = [
            "id",
            "usuario",
            "comic",
            "nombre",
            "correo",
            "rut",
            "cantidad",
            "fecha_hora",
            "codigo",
        ]
        read_only_fields = [
            "id",
            "usuario",
            "nombre",
            "correo",
            "fecha_hora",
            "codigo",
        ]

    def validate(self, attrs):
        form = ReservaForm(data={"rut": attrs["rut"], "cantidad": attrs["cantidad"]})
        if not form.is_valid():
            raise serializers.ValidationError(
                {
                    field: [str(error) for error in errors]
                    for field, errors in form.errors.items()
                }
            )
        attrs.update(form.cleaned_data)
        return attrs

    def create(self, validated_data):
        try:
            return crear_reserva(
                usuario=self.context["request"].user,
                **validated_data,
            )
        except ReservaError as error:
            raise serializers.ValidationError({"detail": str(error)}) from error
