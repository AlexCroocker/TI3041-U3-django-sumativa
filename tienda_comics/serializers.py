from rest_framework import serializers

from .models import Comic, Editorial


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
