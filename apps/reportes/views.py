import csv
from datetime import date, datetime
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse,HttpResponseForbidden
from django.shortcuts import render
from django.db.models import Count,Sum
from apps.prestamos.models import Prestamo
from apps.multas.models import Multa
from apps.catalogo.models import Material
@login_required
def inicio(request):
    if not request.user.tiene_rol("BIBLIOTECARIO","ADMINISTRADOR"): return HttpResponseForbidden()
    qs=Prestamo.objects.all()
    if request.user.tiene_rol("BIBLIOTECARIO") and not request.user.tiene_rol("ADMINISTRADOR"):
        # Reporte operativo, sin exposición de estadísticas globales sensibles.
        pass
    return render(request,"reportes/inicio.html",{"prestamos":qs.count(),"atrasados":qs.filter(estado="ATRASADO").count(),"multas_pendientes":Multa.objects.filter(estado="PENDIENTE").count(),"materiales":Material.objects.filter(activo=True).count()})
def _fecha_csv(valor):
    if not valor:
        return ""
    if isinstance(valor, datetime):
        return timezone.localtime(valor).strftime("%Y-%m-%d %H:%M")
    return valor.isoformat()


def _proteger_celda_csv(valor):
    """
    Evita que datos controlados por usuarios sean interpretados
    como fórmulas al abrir el CSV en una hoja de cálculo.
    """
    if valor is None:
        return ""

    texto = str(valor)
    inicio = texto.lstrip(" \\t\\r\\n")

    if inicio.startswith(("=", "+", "-", "@")):
        return "'" + texto

    return texto
@login_required
def csv_prestamos(request):
    if not request.user.tiene_rol("BIBLIOTECARIO","ADMINISTRADOR"): return HttpResponseForbidden()
    response=HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"]='attachment; filename="reporte_prestamos.csv"'
    response.write("\ufeff")
    writer=csv.writer(response); writer.writerow(["ID","Estudiante","Material","Estado","Fecha préstamo","Vencimiento","Devolución"])
    for p in Prestamo.objects.select_related("estudiante", "ejemplar__material"):
        writer.writerow([
            p.pk,
            _proteger_celda_csv(p.estudiante.email),
            _proteger_celda_csv(p.ejemplar.material.titulo),
            _proteger_celda_csv(p.estado),
            _fecha_csv(p.fecha_prestamo),
            _fecha_csv(p.fecha_vencimiento),
            _fecha_csv(p.fecha_devolucion),
        ])
    return response
