from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    path('project/create/', views.project_create, name='project_create'),
    path('project/<int:project_id>/', views.project_detail, name='project_detail'),
    path('project/<int:project_id>/export/excel/', views.export_excel, name='export_excel'),
    
    path('api/project/<int:project_id>/tasks/', views.api_tasks, name='api_tasks'),
    path('api/task/<str:task_id>/update/', views.api_update_task, name='api_update_task'),
]
