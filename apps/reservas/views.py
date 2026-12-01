from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib import messages
from django.core.exceptions import ObjectDoesNotExist
from .models import Reserva
from .services import crear_reserva,cancelar_reserva
@login_required
def lista(request):
    qs=Reserva.objects.select_related("material","estudiante","ejemplar")
    if request.user.tiene_rol("ESTUDIANTE"): qs=qs.filter(estudiante=request.user)
    elif not request.user.tiene_rol("BIBLIOTECARIO","ADMINISTRADOR"): return HttpResponseForbidden()
    return render(request,"reservas/lista.html",{"reservas":qs})
@login_required
def crear(request,material_id):
    if request.method!="POST": return HttpResponseForbidden()
    try: crear_reserva(actor=request.user,material_id=material_id); messages.success(request,"Reserva creada.")
    except (ValueError,PermissionError) as exc: messages.error(request,str(exc))
    except ObjectDoesNotExist: messages.error(request,"La reserva o el material indicado no existe.")
    return redirect("catalogo:lista")
@login_required
def cancelar(request,pk):
    if request.method!="POST": return HttpResponseForbidden()
    try: cancelar_reserva(actor=request.user,reserva_id=pk); messages.success(request,"Reserva cancelada.")
    except (ValueError,PermissionError) as exc: messages.error(request,str(exc))
    except ObjectDoesNotExist: messages.error(request,"La reserva o el material indicado no existe.")
    return redirect("reservas:lista")
