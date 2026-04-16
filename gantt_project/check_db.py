import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gantt_project.settings')
django.setup()

from django.db import connection
print(f"Base de données utilisée : {connection.vendor}")
print(f"Nom de la base : {connection.settings_dict['NAME']}")