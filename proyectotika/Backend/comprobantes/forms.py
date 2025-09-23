from django import forms
from HOME.models import Comprobante, Pago, Paciente, Cobertura, TipoComprobante, EstadoComprobante, Profesional, MetodoPago, Sesion

class ComprobanteForm(forms.ModelForm):
    class Meta:
        model = Comprobante
        fields = [
            'sesion',
            'paciente',
            'cobertura',
            'tipo_comp',
            'estado_comp',
            'profesional',
            'concepto_comp',
            'importe_total_comp',
            'fecha_emision_comp',
            'observaciones_comp',
        ]
        widgets = {
            'fecha_emision_comp': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['paciente'].queryset = Paciente.objects.filter(user__is_active=True)
        self.fields['cobertura'].queryset = Cobertura.objects.filter(is_active=True)
        self.fields['tipo_comp'].queryset = TipoComprobante.objects.all()
        self.fields['estado_comp'].queryset = EstadoComprobante.objects.all()
        self.fields['profesional'].queryset = Profesional.objects.filter(user__is_active=True)
        self.fields['sesion'].queryset = Sesion.objects.all() # Filtrar según sea necesario, se pueden agregar más filtros
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'

class PagoForm(forms.ModelForm):
    class Meta:
        model = Pago
        fields = [
            'medio_pago',
            'comprobante',
            'importe_pago',
            'fecha_pago',
            'observaciones_pago',
        ]
        widgets = {
            'fecha_pago': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['medio_pago'].queryset = MetodoPago.objects.all()
        # El campo "comprobante" probablemente se establecerá en la vista. Supongo que queres filtrar por comprobantes activos.
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
