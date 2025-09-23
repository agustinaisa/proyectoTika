from django import forms
from HOME.models import Turno, Asistencia, EstadoAsistencia

class TurnoForm(forms.ModelForm):
    class Meta:
        model = Turno
        fields = [
            'paciente',
            'profesional',
            'consultorio',
            'estado_turno',
            'fecha_turno',
            'hora_inicio_turno',
            'hora_fin_turno',
            'motivo_turno',
        ]
        widgets = {
            'fecha_turno': forms.DateInput(attrs={'type': 'date'}),
            'hora_inicio_turno': forms.TimeInput(attrs={'type': 'time'}),
            'hora_fin_turno': forms.TimeInput(attrs={'type': 'time'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Opcional: Añadir clases de bootstrap a los campos del formulario
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'

class AsistenciaForm(forms.ModelForm):
    class Meta:
        model = Asistencia
        fields = ['estado_asistencia', 'observaciones_asis']
        labels = {
            'estado_asistencia': 'Estado',
            'observaciones_asis': 'Observaciones',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['estado_asistencia'].queryset = EstadoAsistencia.objects.filter(is_active=True)
        self.fields['estado_asistencia'].widget.attrs.update({'class': 'form-select form-select-sm'})
        self.fields['observaciones_asis'].widget.attrs.update({'class': 'form-control form-control-sm', 'rows': 2})