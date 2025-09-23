from django.urls import path
from .views import ObservacionListView, ObservacionCreateView

app_name = 'observaciones'

urlpatterns = [
    path('', ObservacionListView.as_view(), name='observacion_list'),
    path('nueva/', ObservacionCreateView.as_view(), name='observacion_create'),
]