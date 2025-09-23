from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from HOME.models import Informe, Paciente, Profesional
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from .forms import InformeForm

class InformeListView(LoginRequiredMixin, ListView):
    model = Informe
    template_name = 'Informes/informe_list.html'
    context_object_name = 'informes'

    def get_queryset(self):
        paciente = get_object_or_404(Paciente, user=self.request.user)
        return Informe.objects.filter(paciente=paciente)

class InformeDetailView(LoginRequiredMixin, DetailView):
    model = Informe
    template_name = 'Informes/informe_detail.html'
    context_object_name = 'informe'

    def get_queryset(self):
        # Ensure that the user can only see their own reports
        paciente = get_object_or_404(Paciente, user=self.request.user)
        return Informe.objects.filter(paciente=paciente)

class InformeCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Informe
    form_class = InformeForm
    template_name = 'Informes/informe_form.html'
    success_url = reverse_lazy('informes:informe_list')

    def test_func(self):
        # Only professionals can create reports
        return Profesional.objects.filter(user=self.request.user).exists()

    def form_valid(self, form):
        # Automatically set the professional if needed, or handle other logic
        # For now, just save the form
        return super().form_valid(form)