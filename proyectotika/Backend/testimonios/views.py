from django.views.generic import ListView
from HOME.models import Testimonio

class TestimonioListView(ListView):
    model = Testimonio
    template_name = 'testimonios/testimonio_list.html'
    context_object_name = 'testimonios'

    def get_queryset(self):
        # Solo muestra testimonios que están activos y publicados
        return Testimonio.objects.filter(is_active=True, estado_publicacion='Publicado')
