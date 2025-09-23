from django.urls import path
from .views import FormularioListView, formulario_detail_view

app_name = 'entrevistas'

urlpatterns = [
    path('', FormularioListView.as_view(), name='formulario_list'),
    path('<int:formulario_id>/', formulario_detail_view, name='formulario_detail'),
]