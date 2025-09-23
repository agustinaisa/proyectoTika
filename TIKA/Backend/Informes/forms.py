from django import forms
from HOME.models import Informe, Paciente, EstadoInforme

class InformeForm(forms.ModelForm):
    class Meta:
        model = Informe
        fields = [
            'paciente',
            'estado_informe',
            'titulo_infor',
            'descripcion_infor',
            'version_actual_infor',
            'url_pdf_firmado_infor',
            'fecha_emision_infor',
        ]
        widgets = {
            'fecha_emision_infor': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['paciente'].queryset = Paciente.objects.filter(user__is_active=True)
        self.fields['estado_informe'].queryset = EstadoInforme.objects.filter(is_active=True)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
