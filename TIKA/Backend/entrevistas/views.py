from django.views.generic import ListView
from django.shortcuts import render, get_object_or_404
from HOME.models import Formulario, Pregunta, Opcion, RespuestaEntrevista, Paciente
from django import forms
from django.http import HttpResponseRedirect
from django.urls import reverse
import datetime
from django.contrib.auth.decorators import login_required

class FormularioListView(ListView):
    model = Formulario
    template_name = 'entrevistas/formulario_list.html'
    context_object_name = 'formularios'

@login_required
def formulario_detail_view(request, formulario_id):
    formulario = get_object_or_404(Formulario, pk=formulario_id)
    paciente = get_object_or_404(Paciente, user=request.user)
    preguntas = formulario.preguntas.all().order_by('orden_preg')

    def get_form_class(preguntas):
        fields = {}
        for pregunta in preguntas:
            field_kwargs = {
                'label': pregunta.texto_preg,
                'required': pregunta.requerido_preg,
            }
            #N.º 1: Texto, 2: Número, 3: Fecha, 4: Opcion
            if pregunta.tipo_preg == 1:
                fields[f'pregunta_{pregunta.id_pregunta}'] = forms.CharField(**field_kwargs)
            elif pregunta.tipo_preg == 2:
                fields[f'pregunta_{pregunta.id_pregunta}'] = forms.IntegerField(**field_kwargs)
            elif pregunta.tipo_preg == 3:
                fields[f'pregunta_{pregunta.id_pregunta}'] = forms.DateField(**field_kwargs)
            elif pregunta.tipo_preg == 4:
                opciones = [(op.id_opcion, op.etiqueta_opt) for op in pregunta.opciones.all()]
                field_kwargs['choices'] = opciones
                fields[f'pregunta_{pregunta.id_pregunta}'] = forms.ChoiceField(**field_kwargs)

        return type('DynamicForm', (forms.Form,), fields)

    DynamicForm = get_form_class(preguntas)

    if request.method == 'POST':
        form = DynamicForm(request.POST)
        if form.is_valid():
            for pregunta in preguntas:
                field_name = f'pregunta_{pregunta.id_pregunta}'
                value = form.cleaned_data[field_name]
                
                respuesta = RespuestaEntrevista(
                    paciente=paciente,
                    pregunta=pregunta,
                    fecha_resp=datetime.date.today()
                )

                if pregunta.tipo_preg == 4: # Opcion
                    opcion = get_object_or_404(Opcion, pk=value)
                    respuesta.opcion = opcion
                    respuesta.valor_texto_resp = opcion.etiqueta_opt
                elif pregunta.tipo_preg == 1: # Texto
                    respuesta.valor_texto_resp = value
                elif pregunta.tipo_preg == 2: # Numero
                    respuesta.valor_numero_resp = value
                elif pregunta.tipo_preg == 3: # Fecha
                    respuesta.valor_fecha_resp = value
                
                respuesta.save()

            return HttpResponseRedirect(reverse('entrevistas:formulario_list'))
    else:
        form = DynamicForm()

    return render(request, 'entrevistas/formulario_detail.html', {
        'form': form,
        'formulario': formulario,
    })