from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render

from .forms import RegistroForm, ReservaForm
from .models import Comic, Editorial, Reserva
from .services import ReservaError, crear_reserva


class InicioSesionView(LoginView):
    template_name = "tienda_comics/login.html"
    next_page = "catalogo"
    redirect_authenticated_user = True


def registro(request):
    if request.user.is_authenticated:
        return redirect("catalogo")

    if request.method == "POST":
        form = RegistroForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            return redirect("catalogo")
    else:
        form = RegistroForm()

    return render(request, "tienda_comics/registro.html", {"form": form})


def catalogo(request):
    comics = Comic.objects.select_related("editorial").all()
    busqueda = request.GET.get("q", "").strip()
    editorial_id = request.GET.get("editorial", "").strip()

    if busqueda:
        comics = comics.filter(titulo__icontains=busqueda)

    if editorial_id:
        if editorial_id.isdecimal():
            comics = comics.filter(editorial_id=editorial_id)
        else:
            comics = comics.none()

    return render(
        request,
        "tienda_comics/catalogo.html",
        {
            "comics": comics,
            "editoriales": Editorial.objects.all(),
            "busqueda": busqueda,
            "editorial_seleccionada": editorial_id,
        },
    )


def detalle_comic(request, pk):
    comic = get_object_or_404(
        Comic.objects.select_related("editorial"),
        pk=pk,
        disponible_venta=True,
    )
    return render(request, "tienda_comics/detalle_comic.html", {"comic": comic})


@login_required
def reserva_comic(request, id_comic):
    comic = get_object_or_404(Comic, pk=id_comic, disponible_venta=True)

    if comic.stock <= 0:
        return render(
            request,
            "tienda_comics/reservar_comic.html",
            {
                "comic": comic,
                "form": ReservaForm(),
                "agotado": True,
            },
        )

    if request.method == "POST":
        form = ReservaForm(request.POST)
        if form.is_valid():
            try:
                reserva = crear_reserva(
                    usuario=request.user,
                    comic=comic,
                    rut=form.cleaned_data["rut"],
                    cantidad=form.cleaned_data["cantidad"],
                )
            except ReservaError as error:
                form.add_error(error.field, str(error))
                comic.refresh_from_db()
                return render(
                    request,
                    "tienda_comics/reservar_comic.html",
                    {"comic": comic, "form": form},
                )

            return redirect("comprobante_reserva", codigo=reserva.codigo)
    else:
        form = ReservaForm()

    return render(
        request,
        "tienda_comics/reservar_comic.html",
        {"comic": comic, "form": form},
    )


@login_required
def comprobante_reserva(request, codigo):
    reserva = get_object_or_404(
        Reserva.objects.select_related("comic", "comic__editorial"),
        codigo=codigo,
        usuario=request.user,
    )
    return render(
        request,
        "tienda_comics/reservar_comic.html",
        {"comprobante": True, "reserva": reserva},
    )


@login_required
def historial_reservas(request):
    reservas = Reserva.objects.filter(usuario=request.user).select_related("comic")
    return render(request, "tienda_comics/historial_reservas.html", {"reservas": reservas})