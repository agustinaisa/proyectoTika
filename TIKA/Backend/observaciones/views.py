from django.views.generic import ListView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from HOME.models import Observacion, Profesional
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from .forms import ObservacionForm

class ObservacionListView(LoginRequiredMixin, ListView):
    model = Observacion
    template_name = 'observaciones/observacion_list.html'
    context_object_name = 'observaciones'

    def get_queryset(self):
        # Solo mostrar observaciones del profesional logueado
        profesional = get_object_or_404(Profesional, user=self.request.user)
        return Observacion.objects.filter(profesional=profesional).order_by('-fecha_obs')

class ObservacionCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Observacion
    form_class = ObservacionForm
    template_name = 'observaciones/observacion_form.html'
    success_url = reverse_lazy('observaciones:observacion_list')

    def test_func(self):
        # Solo los profesionales pueden crear observaciones.
        return Profesional.objects.filter(user=self.request.user).exists()

    def form_valid(self, form):
        # Automáticamente asignar el profesional logueado si no está establecido
        profesional = get_object_or_404(Profesional, user=self.request.user)
        form.instance.profesional = profesional
        return super().form_valid(form)
