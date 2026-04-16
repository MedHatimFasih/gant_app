from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Project, Task, Sprint
import json
from datetime import datetime
import openpyxl
from openpyxl.styles import Font

# Auth Vues
def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

# Vues principales
@login_required
def dashboard(request):
    """Tableau de bord de l'utilisateur"""
    projects = Project.objects.filter(team_members=request.user) | Project.objects.filter(product_owner=request.user) | Project.objects.filter(scrum_master=request.user)
    return render(request, 'gantt_app/dashboard.html', {'projects': projects.distinct()})

@login_required
def project_detail(request, project_id):
    """Affiche le diagramme Gantt d'un projet"""
    project = get_object_or_404(Project, id=project_id)
    sprints = project.sprints.all()
    users = User.objects.all()
    return render(request, 'gantt_app/project_detail.html', {
        'project': project, 
        'sprints': sprints,
        'users': users
    })

# API pour le diagramme Gantt
@login_required
def api_tasks(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    tasks = project.tasks.all()
    data = [
        {
            'id': f"T{task.id}",
            'name': task.name,
            'start': task.start_date.strftime('%Y-%m-%d'),
            'end': task.end_date.strftime('%Y-%m-%d'),
            'progress': task.progress,
            'custom_class': f"status-{task.status.lower().replace('_', '-')}",
            'dependencies': f"T{task.parent_task.id}" if task.parent_task else "",
            'color': task.color
        }
        for task in tasks
    ]
    return JsonResponse(data, safe=False)

@csrf_exempt
@login_required
def api_update_task(request, task_id):
    if request.method == 'POST':
        try:
            # On retire le préfixe 'T' si présent
            actual_id = task_id[1:] if task_id.startswith('T') else task_id
            data = json.loads(request.body)
            task = get_object_or_404(Task, id=actual_id)
            
            if 'start' in data:
                task.start_date = datetime.strptime(data['start'], '%Y-%m-%d').date()
            if 'end' in data:
                task.end_date = datetime.strptime(data['end'], '%Y-%m-%d').date()
            if 'progress' in data:
                task.progress = int(data['progress'])
            if 'status' in data:
                task.status = data['status']
            if 'color' in data:
                task.color = data['color']
            
            task.save()
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error'}, status=405)

# Export Excel
@login_required
def export_excel(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    tasks = project.tasks.all()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Tasks"

    columns = ['ID', 'Task Name', 'Assigned To', 'Duration (h)', 'Status', 'Start Date', 'End Date', 'Progress (%)']
    for col_num, column_title in enumerate(columns, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.value = column_title
        cell.font = Font(bold=True)

    for row_num, task in enumerate(tasks, 2):
        ws.cell(row=row_num, column=1).value = task.id
        ws.cell(row=row_num, column=2).value = task.name
        ws.cell(row=row_num, column=3).value = task.assigned_to.username if task.assigned_to else 'Unassigned'
        ws.cell(row=row_num, column=4).value = task.duration_estimation
        ws.cell(row=row_num, column=5).value = task.get_status_display()
        ws.cell(row=row_num, column=6).value = task.start_date.strftime('%Y-%m-%d')
        ws.cell(row=row_num, column=7).value = task.end_date.strftime('%Y-%m-%d')
        ws.cell(row=row_num, column=8).value = task.progress

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename={project.name}_tasks.xlsx'
    wb.save(response)
    return response

# Vue pour créer un projet (PO/SM selection)
@login_required
def project_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        po_id = request.POST.get('product_owner')
        sm_id = request.POST.get('scrum_master')
        
        project = Project.objects.create(
            name=name,
            description=description,
            product_owner=User.objects.get(id=po_id) if po_id else None,
            scrum_master=User.objects.get(id=sm_id) if sm_id else None
        )
        project.team_members.add(request.user)
        return redirect('dashboard')
        
    users = User.objects.all()
    return render(request, 'gantt_app/project_create.html', {'users': users})
