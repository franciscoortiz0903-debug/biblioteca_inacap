from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render,redirect
from django.contrib import messages
from django.core.exceptions import ObjectDoesNotExist
from .models import Multa
from .services import registrar_pago
@login_required
def lista(request):
    qs=Multa.objects.select_related("estudiante","prestamo")
    if request.user.tiene_rol("ESTUDIANTE"): qs=qs.filter(estudiante=request.user)
    elif not request.user.tiene_rol("BIBLIOTECARIO","ADMINISTRADOR"): return HttpResponseForbidden()
    return render(request,"multas/lista.html",{"multas":qs})
@login_required
def pagar(request,pk):
    if request.method!="POST": return HttpResponseForbidden()
    try: registrar_pago(actor=request.user,multa_id=pk,referencia=request.POST.get("referencia","")); messages.success(request,"Pago registrado.")
    except (ValueError,PermissionError) as exc: messages.error(request,str(exc))
    except ObjectDoesNotExist: messages.error(request,"La multa indicada no existe.")
    return redirect("multas:lista")
