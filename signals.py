"""Invalidate cached context-processor data when tournaments change."""
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.tournaments.models import Tournament


@receiver([post_save, post_delete], sender=Tournament)
def _clear_tournament_cache(sender, **kwargs):
    from apps.core.context_processors import clear_tournament_cache
    clear_tournament_cache()
