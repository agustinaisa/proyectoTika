from django.urls import path
from .views import (
    TurnoListView,
    TurnoCreateView,
    TurnoUpdateView,
    soft_delete_turno,
    AsistenciaDiaView
)

app_name = 'gestion_turnos'

urlpatterns = [
    path('', TurnoListView.as_view(), name='lista_turnos'),
    path('nuevo/', TurnoCreateView.as_view(), name='crear_turno'),
    path('<int:pk>/editar/', TurnoUpdateView.as_view(), name='editar_turno'),
    path('<int:pk>/eliminar/', soft_delete_turno, name='eliminar_turno'),
    path('asistencia/', AsistenciaDiaView.as_view(), name='asistencia_dia'),
]
