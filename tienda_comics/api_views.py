from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ReadOnlyModelViewSet

from .models import Comic, Editorial
from .serializers import ComicSerializer, EditorialSerializer


class EditorialViewSet(ReadOnlyModelViewSet):
    queryset = Editorial.objects.all()
    serializer_class = EditorialSerializer
    authentication_classes = ()
    permission_classes = (AllowAny,)


class ComicViewSet(ReadOnlyModelViewSet):
    serializer_class = ComicSerializer
    authentication_classes = ()
    permission_classes = (AllowAny,)

    def get_queryset(self):
        comics = Comic.objects.filter(disponible_venta=True).select_related("editorial")

        if self.action != "list":
            return comics

        editorial_id = self.request.query_params.get("editorial", "").strip()
        if editorial_id:
            if not editorial_id.isdecimal():
                return comics.none()
            comics = comics.filter(editorial_id=editorial_id)

        buscar = self.request.query_params.get("buscar", "").strip()
        if buscar:
            comics = comics.filter(titulo__icontains=buscar)

        return comics
