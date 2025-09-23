from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView, View
from django.urls import reverse_lazy
from HOME.models import Turno, Asistencia, Profesional
from .forms import TurnoForm, AsistenciaForm
from datetime import date
from django.utils import timezone
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

class TurnoListView(ListView):
    model = Turno
    template_name = 'gestion_turnos/turno_list.html'
    context_object_name = 'turnos'

    def get_queryset(self):
        # Ordena y filtra los turnos no eliminados
        return Turno.objects.filter(DELETE=False).order_by('-fecha_turno', '-hora_inicio_turno')

class TurnoCreateView(CreateView):
    model = Turno
    form_class = TurnoForm
    template_name = 'gestion_turnos/turno_form.html'
    success_url = reverse_lazy('gestion_turnos:lista_turnos')

class TurnoUpdateView(UpdateView):
    model = Turno
    form_class = TurnoForm
    template_name = 'gestion_turnos/turno_form.html'
    success_url = reverse_lazy('gestion_turnos:lista_turnos')

def soft_delete_turno(request, pk):
    turno = get_object_or_404(Turno, pk=pk)
    if request.method == 'POST':
        turno.DELETE = True
        turno.save()
        return redirect('gestion_turnos:lista_turnos')
    return render(request, 'gestion_turnos/turno_confirm_delete.html', {'object': turno})

class AsistenciaDiaView(LoginRequiredMixin, UserPassesTestMixin, View):
    template_name = 'gestion_turnos/asistencia_dia.html'

    def test_func(self):
        # Solo los profesionales pueden acceder a esta vista.
        return Profesional.objects.filter(user=self.request.user).exists()

    def get(self, request, *args, **kwargs):
        fecha_str = request.GET.get('fecha', date.today().isoformat())
        try:
            fecha_seleccionada = date.fromisoformat(fecha_str)
        except (ValueError, TypeError):
            fecha_seleccionada = date.today()

        turnos_del_dia = Turno.objects.filter(fecha_turno=fecha_seleccionada, DELETE=False).order_by('hora_inicio_turno')
        
        turnos_con_form = []
        for turno in turnos_del_dia:
            asistencia = Asistencia.objects.filter(turno=turno).first()
            form = AsistenciaForm(instance=asistencia)
            turnos_con_form.append((turno, form, asistencia is not None))

        context = {
            'fecha_seleccionada': fecha_seleccionada,
            'turnos_con_form': turnos_con_form,
        }
        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):
        fecha_str = request.GET.get('fecha', date.today().isoformat())
        try:
            fecha_seleccionada = date.fromisoformat(fecha_str)
        except (ValueError, TypeError):
            fecha_seleccionada = date.today()

        turno_id = request.POST.get('turno_id')
        turno = get_object_or_404(Turno, pk=turno_id)
        
        asistencia, created = Asistencia.objects.get_or_create(turno=turno)
        
        form = AsistenciaForm(request.POST, instance=asistencia)
        
        if form.is_valid():
            asistencia = form.save(commit=False)
            asistencia.timestamp_marcacion = timezone.now()
            asistencia.save()
            return redirect(f"{request.path}?fecha={fecha_seleccionada.isoformat()}")
        
        # Si el formulario no es válido, recargar la página con errores
        turnos_del_dia = Turno.objects.filter(fecha_turno=fecha_seleccionada, DELETE=False).order_by('hora_inicio_turno')
        turnos_con_form = []
        for t in turnos_del_dia:
            if t.pk == turno.pk: # Este es el turno que se acaba de enviar
                turnos_con_form.append((t, form, asistencia is not None))
            else:
                existing_asistencia = Asistencia.objects.filter(turno=t).first()
                turnos_con_form.append((t, AsistenciaForm(instance=existing_asistencia), existing_asistencia is not None))

        context = {
            'fecha_seleccionada': fecha_seleccionada,
            'turnos_con_form': turnos_con_form,
        }
        return render(request, self.template_name, context)
