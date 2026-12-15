from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth.views import LogoutView
from django.urls import include, path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from tienda_comics import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/", include("tienda_comics.api_urls")),
    path("accounts/login/", views.InicioSesionView.as_view(), name="login"),
    path("accounts/logout/", LogoutView.as_view(next_page="catalogo"), name="logout"),
    path("accounts/register/", views.registro, name="registro"),
    path("", views.catalogo, name="catalogo"),
    path("comics/<int:pk>/", views.detalle_comic, name="detalle_comic"),
    path("reserva/<int:id_comic>/", views.reserva_comic, name="reserva_comic"),
    path("reservas/", views.historial_reservas, name="historial_reservas"),
    path(
        "reserva/comprobante/<uuid:codigo>/",
        views.comprobante_reserva,
        name="comprobante_reserva",
    ),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
