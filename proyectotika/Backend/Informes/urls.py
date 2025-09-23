from django.urls import path
from .views import InformeListView, InformeDetailView, InformeCreateView

app_name = 'informes'

urlpatterns = [
    path('', InformeListView.as_view(), name='informe_list'),
    path('<int:pk>/', InformeDetailView.as_view(), name='informe_detail'),
    path('nuevo/', InformeCreateView.as_view(), name='informe_create'),
]