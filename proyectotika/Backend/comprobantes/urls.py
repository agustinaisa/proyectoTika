from django.urls import path
from .views import ComprobanteListView, ComprobanteDetailView, ComprobanteCreateView

app_name = 'comprobantes'

urlpatterns = [
    path('', ComprobanteListView.as_view(), name='comprobante_list'),
    path('<int:pk>/', ComprobanteDetailView.as_view(), name='comprobante_detail'),
    path('nuevo/', ComprobanteCreateView.as_view(), name='comprobante_create'),
]