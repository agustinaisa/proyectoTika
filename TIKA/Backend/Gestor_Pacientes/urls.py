from django.urls import path
from . import views

app_name = 'Gestor_Pacientes'

urlpatterns = [
    path('registro/', views.registro_paciente_view, name='registro_paciente'),
    path('registro-profesional/', views.registro_profesional_view, name='registro_profesional'),
]