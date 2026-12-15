from rest_framework.routers import DefaultRouter

from .api_views import ComicViewSet, EditorialViewSet, ReservaViewSet

router = DefaultRouter()
router.register("editoriales", EditorialViewSet, basename="editorial")
router.register("comics", ComicViewSet, basename="comic")
router.register("reservas", ReservaViewSet, basename="reserva")

urlpatterns = router.urls
