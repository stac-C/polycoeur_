from django.core.management.base import BaseCommand
from django.conf import settings
from articles.models import Article
import os

class Command(BaseCommand):
    help = 'Assigne une image par défaut aux articles n\'ayant pas d\'image (attend media/default/article-default.jpg)'

    def handle(self, *args, **options):
        default_rel = 'default/article-default.jpg'
        default_path = os.path.join(settings.MEDIA_ROOT, default_rel)
        if not os.path.exists(default_path):
            self.stdout.write(self.style.ERROR(f"Fichier par défaut non trouvé: {default_path}. Placez une image à cette emplacement avant d'exécuter la commande."))
            return

        qs = Article.objects.filter(image__isnull=True)
        total = qs.count()
        if total == 0:
            self.stdout.write(self.style.SUCCESS('Tous les articles ont déjà une image.'))
            return

        for a in qs:
            a.image = default_rel
            a.save(update_fields=['image'])
            self.stdout.write(f"Mise à jour: {a.title}")

        self.stdout.write(self.style.SUCCESS(f"Assigné l'image par défaut à {total} articles."))