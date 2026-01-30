"""
Signaux Django pour gérer la dénormalisation des compteurs de likes.
Quand on ajoute/retire un like via la M2M liked_by, on met à jour le champ likes_count_denorm.
"""
from django.db.models.signals import m2m_changed
from django.dispatch import receiver
import logging

logger = logging.getLogger(__name__)


def update_likes_count_denorm(sender, instance, action, **kwargs):
    """
    Signal handler que se déclenche quand la relation M2M liked_by change.
    Recompute le compteur dénormalisé.
    
    Args:
        sender: le modèle through de la M2M (Article.liked_by.through)
        instance: l'instance Article affectée
        action: 'pre_add', 'post_add', 'pre_remove', 'post_remove', 'pre_clear', 'post_clear'
        **kwargs: autres paramètres
    """
    # post_add/post_remove/post_clear indiquent que la relation a changé
    if action in ['post_add', 'post_remove', 'post_clear']:
        try:
            old_count = instance.likes_count_denorm
            instance.likes_count_denorm = instance.liked_by.count()
            instance.save(update_fields=['likes_count_denorm'])
            logger.info(f"✓ Signal m2m_changed: Article '{instance.title}' likes: {old_count} -> {instance.likes_count_denorm}")
        except Exception as e:
            logger.error(f"✗ Error in signal handler: {e}")


# Register the signal when this module is imported
# We import Article here to avoid circular imports in apps.py
from .models import Article
m2m_changed.connect(update_likes_count_denorm, sender=Article.liked_by.through, dispatch_uid='update_article_likes_count')

