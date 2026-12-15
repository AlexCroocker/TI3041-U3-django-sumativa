from rest_framework import mixins
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.viewsets import GenericViewSet, ReadOnlyModelViewSet

from .models import Comic, Editorial, Reserva
from .serializers import (
    ComicSerializer,
    EditorialSerializer,
    ReservaSerializer,
    StaffComicSerializer,
)


class EditorialViewSet(ReadOnlyModelViewSet):
    queryset = Editorial.objects.all()
    serializer_class = EditorialSerializer
    authentication_classes = ()
    permission_classes = (AllowAny,)


class ComicViewSet(ReadOnlyModelViewSet):
    serializer_class = ComicSerializer
    permission_classes = (AllowAny,)

    def get_permissions(self):
        if self.action == "partial_update":
            return [IsAdminUser()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.request.user.is_staff:
            return StaffComicSerializer
        return self.serializer_class

    def get_queryset(self):
        comics = Comic.objects.select_related("editorial")
        if not self.request.user.is_staff:
            comics = comics.filter(disponible_venta=True)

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

    def partial_update(self, request, *args, **kwargs):
        kwargs["partial"] = True
        return mixins.UpdateModelMixin.update(self, request, *args, **kwargs)

    def perform_update(self, serializer):
        serializer.save()


class ReservaViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    GenericViewSet,
):
    serializer_class = ReservaSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Reserva.objects.filter(usuario=self.request.user).select_related("comic")
