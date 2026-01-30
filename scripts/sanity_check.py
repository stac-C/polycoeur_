import os
import django
import sys

# Ensure project root is on sys.path so the project package can be imported
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'polycoeur.settings')
django.setup()

from django.test import Client
from articles.models import Category, Article
from django.conf import settings

# Allow test client host used by Django's test Client
try:
    # overwrite for the duration of this script
    settings.ALLOWED_HOSTS = getattr(settings, 'ALLOWED_HOSTS', []) + ['testserver', 'localhost', '127.0.0.1']
except Exception:
    pass

# Ensure at least one category and article exist
if not Category.objects.exists():
    Category.objects.create(name='Général', slug='general')

category = Category.objects.first()

if not Article.objects.exists():
    Article.objects.create(title='Article de test', slug='article-de-test', category=category, content='Contenu de test pour vérifier le rendu des templates.')

article = Article.objects.first()

client = Client()

urls = [
    '/articles/',
    f'/articles/category/{category.slug}/',
    f'/articles/article/{article.slug}/',
]

ok = True
for url in urls:
    resp = client.get(url)
    print(f'GET {url} -> status {resp.status_code}')
    if resp.status_code != 200:
        ok = False
        print('--- response snippet ---')
        try:
            print(resp.content.decode('utf-8')[:1000])
        except Exception:
            print(repr(resp.content)[:1000])

if ok:
    print('\nSanity checks passed: pages rendered successfully.')
else:
    print('\nSanity checks found errors. See snippets above.')
