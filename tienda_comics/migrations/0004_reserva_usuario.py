from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


LEGACY_USERNAME = "reservas_anteriores"


def asignar_reservas_anteriores(apps, schema_editor):
    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    Reserva = apps.get_model("tienda_comics", "Reserva")
    legacy_user, _ = User.objects.using(schema_editor.connection.alias).get_or_create(
        username=LEGACY_USERNAME,
        defaults={
            "first_name": "Reservas anteriores",
            "email": "reservas-anteriores@example.invalid",
            "is_active": False,
        },
    )
    if legacy_user.is_active:
        legacy_user.is_active = False
        legacy_user.save(update_fields=["is_active"])
    Reserva.objects.using(schema_editor.connection.alias).filter(
        usuario__isnull=True,
    ).update(usuario=legacy_user.pk)


def desasignar_reservas_anteriores(apps, schema_editor):
    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    Reserva = apps.get_model("tienda_comics", "Reserva")
    legacy_user = User.objects.using(schema_editor.connection.alias).filter(
        username=LEGACY_USERNAME,
    ).first()
    if legacy_user is not None:
        Reserva.objects.using(schema_editor.connection.alias).filter(
            usuario=legacy_user.pk,
        ).update(usuario=None)


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("tienda_comics", "0003_comic_descuento_alter_comic_id_alter_comic_portada_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="reserva",
            name="usuario",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="reservas",
                to=settings.AUTH_USER_MODEL,
                verbose_name="cuenta",
            ),
        ),
        migrations.RunPython(
            asignar_reservas_anteriores,
            desasignar_reservas_anteriores,
        ),
        migrations.AlterField(
            model_name="reserva",
            name="usuario",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="reservas",
                to=settings.AUTH_USER_MODEL,
                verbose_name="cuenta",
            ),
        ),
    ]