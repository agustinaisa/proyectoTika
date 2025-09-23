from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from HOME.models import Comprobante, Paciente, Profesional
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from .forms import ComprobanteForm

class ComprobanteListView(LoginRequiredMixin, ListView):
    model = Comprobante
    template_name = 'comprobantes/comprobante_list.html'
    context_object_name = 'comprobantes'

    def get_queryset(self):
        # Filter by patient if the user is a patient, or show all if professional
        if Paciente.objects.filter(user=self.request.user).exists():
            paciente = get_object_or_404(Paciente, user=self.request.user)
            return Comprobante.objects.filter(paciente=paciente).order_by('-fecha_emision_comp')
        elif Profesional.objects.filter(user=self.request.user).exists():
            return Comprobante.objects.all().order_by('-fecha_emision_comp')
        return Comprobante.objects.none() # No comprobantes for other users

class ComprobanteDetailView(LoginRequiredMixin, DetailView):
    model = Comprobante
    template_name = 'comprobantes/comprobante_detail.html'
    context_object_name = 'comprobante'

    def get_queryset(self):
        # Ensure users can only see their own comprobantes or all if professional
        if Paciente.objects.filter(user=self.request.user).exists():
            paciente = get_object_or_404(Paciente, user=self.request.user)
            return Comprobante.objects.filter(paciente=paciente)
        elif Profesional.objects.filter(user=self.request.user).exists():
            return Comprobante.objects.all()
        return Comprobante.objects.none()

class ComprobanteCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Comprobante
    form_class = ComprobanteForm
    template_name = 'comprobantes/comprobante_form.html'
    success_url = reverse_lazy('comprobantes:comprobante_list')

    def test_func(self):
        return Profesional.objects.filter(user=self.request.user).exists()
        # Solo los profesionales pueden crear comprobantes.

    def form_valid(self, form):
        if not form.instance.profesional:
            profesional = get_object_or_404(Profesional, user=self.request.user)
            form.instance.profesional = profesional
        return super().form_valid(form)
        # Establecer automáticamente el profesional si aún no se ha establecido en el formulario.
