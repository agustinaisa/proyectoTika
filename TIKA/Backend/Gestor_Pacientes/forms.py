from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from HOME.models import Paciente, Profesional

class PacienteUserForm(UserCreationForm):
    email = forms.EmailField(max_length=254, help_text='Requerido. Ingrese una dirección de correo válida.')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('email', 'first_name', 'last_name')

class PacienteForm(forms.ModelForm):
    class Meta:
        model = Paciente
        fields = [
            'dni_paciente',
            'fecha_nacimiento',
            'telefono_paciente',
            'direccion',
            'ciudad',
            'provincia',
            'contacto_emergencia',
            'notas_paciente',
        ]
        widgets = {
            'fecha_nacimiento': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'

class ProfesionalUserForm(UserCreationForm):
    email = forms.EmailField(max_length=254, help_text='Requerido. Ingrese una dirección de correo válida.')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('email', 'first_name', 'last_name')

class ProfesionalForm(forms.ModelForm):
    class Meta:
        model = Profesional
        fields = [
            'especialidad',
            'telefono_profes',
            'matricula_profes',
            'horario_atencion',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
