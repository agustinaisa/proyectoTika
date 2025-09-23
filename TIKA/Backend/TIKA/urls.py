"""
URL configuration for TIKA project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('turnos/', include('Gestion_Turnos.urls')),
    path('pacientes/', include('Gestor_Pacientes.urls')),
    path('faq/', include('FAQ.urls')),
    path('testimonios/', include('testimonios.urls')),
    path('entrevistas/', include('entrevistas.urls')),
    path('informes/', include('Informes.urls')),
    path('observaciones/', include('observaciones.urls')),
    path('comprobantes/', include('comprobantes.urls')),
    path('', include('HOME.urls')),
]