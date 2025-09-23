from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.db import transaction
from .forms import PacienteUserForm, PacienteForm, ProfesionalUserForm, ProfesionalForm

@transaction.atomic
def registro_paciente_view(request):
    if request.method == 'POST':
        user_form = PacienteUserForm(request.POST)
        paciente_form = PacienteForm(request.POST)
        if user_form.is_valid() and paciente_form.is_valid():
            user = user_form.save()
            paciente = paciente_form.save(commit=False)
            paciente.user = user
            paciente.save()
            login(request, user)
            return redirect('gestion_turnos:lista_turnos')
    else:
        user_form = PacienteUserForm()
        paciente_form = PacienteForm()
    
    return render(request, 'Gestor_Pacientes/registro_paciente.html', {
        'user_form': user_form,
        'paciente_form': paciente_form
    })

@transaction.atomic
def registro_profesional_view(request):
    if request.method == 'POST':
        user_form = ProfesionalUserForm(request.POST)
        profesional_form = ProfesionalForm(request.POST)
        if user_form.is_valid() and profesional_form.is_valid():
            user = user_form.save()
            profesional = profesional_form.save(commit=False)
            profesional.user = user
            profesional.save()
            login(request, user)
            return redirect('gestion_turnos:lista_turnos')
    else:
        user_form = ProfesionalUserForm()
        profesional_form = ProfesionalForm()
    
    return render(request, 'Gestor_Pacientes/registro_profesional.html', {
        'user_form': user_form,
        'profesional_form': profesional_form
    })