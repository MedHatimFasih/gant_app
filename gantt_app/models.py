from django.db import models
from django.contrib.auth.models import User

class Project(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Rôles Scrum
    product_owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='po_projects')
    scrum_master = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='sm_projects')
    team_members = models.ManyToManyField(User, related_name='team_projects', blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name

class Sprint(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='sprints')
    name = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField()
    goal = models.TextField(blank=True)

    def __str__(self):
        return f"{self.project.name} - {self.name}"

class Task(models.Model):
    STATUS_CHOICES = [
        ('NOT_STARTED', 'Not Started'),
        ('STARTED', 'Started'),
        ('APPROVED', 'Approved'),
        ('NOT_APPROVED', 'Not Approved'),
        ('DECLINED', 'Declined'),
        ('FINISHED', 'Finished'),
    ]
    
    COLOR_CHOICES = [
        ('#4f46e5', 'Indigo'),
        ('#ef4444', 'Red'),
        ('#f59e0b', 'Amber'),
        ('#10b981', 'Emerald'),
        ('#3b82f6', 'Blue'),
        ('#8b5cf6', 'Violet'),
        ('#ec4899', 'Pink'),
    ]
    
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    sprint = models.ForeignKey(Sprint, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Dates pour le Gantt
    start_date = models.DateField()
    end_date = models.DateField()
    
    duration_estimation = models.IntegerField(default=0, help_text="Estimation de durée en heures")
    color = models.CharField(max_length=20, choices=COLOR_CHOICES, default='#4f46e5')
    
    progress = models.IntegerField(default=0) # 0 to 100
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='NOT_STARTED')
    
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tasks')
    parent_task = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True)
    
    def __str__(self):
        return self.name
