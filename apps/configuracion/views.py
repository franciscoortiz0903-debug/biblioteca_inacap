from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render,redirect
from .services import obtener_parametros,actualizar_parametros
from .forms import ParametroForm
from django.contrib import messages
@login_required
def configuracion_view(request):
    if not request.user.tiene_rol("ADMINISTRADOR"): return HttpResponseForbidden()
    obj=obtener_parametros(); form=ParametroForm(request.POST or None,instance=obj)
    if request.method=="POST" and form.is_valid():
        actualizar_parametros(actor=request.user,**form.cleaned_data); messages.success(request,"Configuración actualizada."); return redirect("configuracion:inicio")
    return render(request,"configuracion/form.html",{"form":form})
