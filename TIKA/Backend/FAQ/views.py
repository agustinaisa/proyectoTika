from django.views.generic import ListView
from HOME.models import FAQ

class FAQListView(ListView):
    model = FAQ
    template_name = 'FAQ/faq_list.html'
    context_object_name = 'faqs'