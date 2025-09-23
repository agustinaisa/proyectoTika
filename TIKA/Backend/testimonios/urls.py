from django.urls import path
from .views import TestimonioListView

app_name = 'testimonios'

urlpatterns = [
    path('', TestimonioListView.as_view(), name='testimonio_list'),
]