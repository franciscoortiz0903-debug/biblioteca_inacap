from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render,redirect
from django.contrib import messages
from django.core.exceptions import ObjectDoesNotExist
from .models import Prestamo
from .services import crear_prestamo,devolver_prestamo,renovar_prestamo
@login_required
def lista(request):
    qs=Prestamo.objects.select_related("estudiante","ejemplar__material")
    if request.user.tiene_rol("ESTUDIANTE"): qs=qs.filter(estudiante=request.user)
    elif not request.user.tiene_rol("BIBLIOTECARIO","ADMINISTRADOR"): return HttpResponseForbidden()
    return render(request,"prestamos/lista.html",{"prestamos":qs})
@login_required
def crear(request):
    if not request.user.tiene_rol("BIBLIOTECARIO","ADMINISTRADOR"): return HttpResponseForbidden()
    if request.method=="POST":
        try:
            crear_prestamo(actor=request.user,estudiante_id=request.POST.get("estudiante_id"),ejemplar_id=request.POST.get("ejemplar_id"),reserva_id=request.POST.get("reserva_id") or None)
            messages.success(request,"Préstamo registrado.")
            return redirect("prestamos:lista")
        except (ValueError,PermissionError,TypeError) as exc: messages.error(request,str(exc))
        except ObjectDoesNotExist: messages.error(request,"El estudiante, ejemplar o reserva indicado no existe.")
    from apps.reservas.models import Reserva
    reserva=None
    rid=request.POST.get("reserva_id") or request.GET.get("reserva")
    if rid:
        try: reserva=Reserva.objects.get(pk=rid,estado=Reserva.Estado.DISPONIBLE)
        except (ObjectDoesNotExist,ValueError): reserva=None
    from apps.accounts.models import User
    from apps.catalogo.models import Ejemplar
    return render(request,"prestamos/crear.html",{"estudiantes":User.objects.filter(rol="ESTUDIANTE",is_active=True),"ejemplares":Ejemplar.objects.filter(estado__in=["DISPONIBLE","RESERVADO"]),"reserva":reserva})
@login_required
def devolver(request,pk):
    if request.method!="POST": return HttpResponseForbidden()
    try: devolver_prestamo(actor=request.user,prestamo_id=pk,condicion=request.POST.get("condicion","BUENA")); messages.success(request,"Devolución registrada.")
    except (ValueError,PermissionError) as exc: messages.error(request,str(exc))
    except ObjectDoesNotExist: messages.error(request,"El préstamo indicado no existe.")
    return redirect("prestamos:lista")
@login_required
def renovar(request,pk):
    if request.method!="POST": return HttpResponseForbidden()
    try: renovar_prestamo(actor=request.user,prestamo_id=pk); messages.success(request,"Préstamo renovado.")
    except (ValueError,PermissionError) as exc: messages.error(request,str(exc))
    except ObjectDoesNotExist: messages.error(request,"El préstamo indicado no existe.")
    return redirect("prestamos:lista")
