from django import forms
from HOME.models import Observacion, Profesional, Sesion

class ObservacionForm(forms.ModelForm):
    class Meta:
        model = Observacion
        fields = [
            'profesional',
            'sesion',
            'fecha_obs',
            'es_publica',
            'tipo_obs',
            'titulo_obs',
            'contenido_obs',
        ]
        widgets = {
            'fecha_obs': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['profesional'].queryset = Profesional.objects.filter(user__is_active=True)
        self.fields['sesion'].queryset = Sesion.objects.all() # Or filter by professional/patient
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
