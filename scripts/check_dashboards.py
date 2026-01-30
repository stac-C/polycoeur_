"""
Script simple pour vérifier les pages dashboards (admin + user) en utilisant le client Django
Ce script doit être lancé depuis la racine du projet (même dossier que manage.py)
Il crée des utilisateurs de test si nécessaires, force le login et effectue des requêtes GET.
"""
import os
import sys

# ajouter workspace root
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'polycoeur.settings')

import django
django.setup()

from django.contrib.auth import get_user_model
from django.test import Client
from django.contrib.auth.models import User

User = get_user_model()

c = Client()

# ensure test users
ADMIN_USERNAME = '__chk_admin__'
ADMIN_PASSWORD = 'pass_admin_123'
USER_USERNAME = '__chk_user__'
USER_PASSWORD = 'pass_user_123'

admin = None
user = None

try:
    admin = User.objects.get(username=ADMIN_USERNAME)
    print('Admin exists')
except User.DoesNotExist:
    admin = User.objects.create_superuser(username=ADMIN_USERNAME, email='admin@example.com', password=ADMIN_PASSWORD)
    print('Admin created')

try:
    user = User.objects.get(username=USER_USERNAME)
    print('User exists')
except User.DoesNotExist:
    user = User.objects.create_user(username=USER_USERNAME, email='user@example.com', password=USER_PASSWORD)
    print('User created')

results = []

# admin pages to check
admin_paths = [
    '/articles/dashboard/admin/',
    '/articles/dashboard/admin/data/',
]

# user pages to check
user_paths = [
    '/articles/dashboard/user/',
    '/articles/dashboard/user/data/',
]

print('\nChecking admin endpoints...')
logged_in = c.login(username=ADMIN_USERNAME, password=ADMIN_PASSWORD)
print('Logged in as admin:', logged_in)
for p in admin_paths:
    r = c.get(p)
    print(f'GET {p} ->', r.status_code)
    if r.status_code != 200:
        print('  Content snippet:', r.content[:500])
    results.append((p, r.status_code, r.content[:500]))

c.logout()

print('\nChecking user endpoints...')
logged_in = c.login(username=USER_USERNAME, password=USER_PASSWORD)
print('Logged in as user:', logged_in)
for p in user_paths:
    r = c.get(p)
    print(f'GET {p} ->', r.status_code)
    if r.status_code != 200:
        print('  Content snippet:', r.content[:500])
    results.append((p, r.status_code, r.content[:500]))

# also check JSON with ?days param
print('\nChecking JSON endpoints with ?days=7...')
# check admin JSON as admin
c.logout()
logged_in = c.login(username=ADMIN_USERNAME, password=ADMIN_PASSWORD)
print('Re-logged in as admin for JSON check:', logged_in)
for p in ['/articles/dashboard/admin/data/?days=7']:
    r = c.get(p)
    print(f'GET {p} ->', r.status_code)
    if r.status_code == 200:
        try:
            print('  JSON keys:', list(r.json().keys()))
        except Exception as e:
            print('  JSON parse error:', e)
    elif r.status_code in (301,302,303,307,308):
        print('  Redirect to:', r.get('Location'))
    else:
        print('  Content snippet:', r.content[:500])

# check user JSON as user
c.logout()
logged_in = c.login(username=USER_USERNAME, password=USER_PASSWORD)
print('Re-logged in as user for JSON check:', logged_in)
for p in ['/articles/dashboard/user/data/?days=7']:
    r = c.get(p)
    print(f'GET {p} ->', r.status_code)
    if r.status_code == 200:
        try:
            print('  JSON keys:', list(r.json().keys()))
        except Exception as e:
            print('  JSON parse error:', e)
    elif r.status_code in (301,302,303,307,308):
        print('  Redirect to:', r.get('Location'))
    else:
        print('  Content snippet:', r.content[:500])

print('\nDone')
