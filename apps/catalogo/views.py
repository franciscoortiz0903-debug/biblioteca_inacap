from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from .models import Material, Ejemplar
from .forms import MaterialForm, EjemplarForm
from .services import buscar_materiales, gestionar_baja_ejemplar
from django.contrib import messages
from django.core.exceptions import ObjectDoesNotExist

def lista_materiales(request):
    return render(request, "catalogo/lista.html", {"materiales": buscar_materiales(request.GET.get("q","")), "q": request.GET.get("q","")})

@login_required
def crear_material(request):
    if not request.user.tiene_rol("BIBLIOTECARIO","ADMINISTRADOR"): return HttpResponseForbidden()
    form = MaterialForm(request.POST or None)
    if request.method == "POST" and form.is_valid(): form.save(); return redirect("catalogo:lista")
    return render(request,"catalogo/form.html",{"form":form,"titulo":"Crear material"})

@login_required
def crear_ejemplar(request):
    if not request.user.tiene_rol("BIBLIOTECARIO","ADMINISTRADOR"): return HttpResponseForbidden()
    form = EjemplarForm(request.POST or None)
    if request.method == "POST" and form.is_valid(): form.save(); return redirect("catalogo:lista")
    return render(request,"catalogo/form.html",{"form":form,"titulo":"Crear ejemplar"})

@login_required
def dar_baja(request, pk):
    if request.method != "POST": return HttpResponseForbidden()
    try: gestionar_baja_ejemplar(actor=request.user, ejemplar_id=pk, motivo=request.POST.get("motivo",""))
    except (ValueError, PermissionError) as exc: messages.error(request,str(exc))
    except ObjectDoesNotExist: messages.error(request,"El ejemplar indicado no existe.")
    return redirect("catalogo:lista")
