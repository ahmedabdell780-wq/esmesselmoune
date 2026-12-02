"""
Global template context processors for TurniQ.
Injected into every template via TEMPLATES settings.

Performance notes: these run on *every* render, so the tournament lookups are cached for a
short time (invalidated by apps.core.signals when a Tournament changes) and the per-user
values are lazy: they only hit the database if a template actually reads them.
"""
from django.core.cache import cache
from django.utils.functional import SimpleLazyObject

from apps.core.models import SiteSettings
from apps.tournaments.models import Tournament

CACHE_TTL = 60
_MISSING = object()

ACTIVE_KEY = 'ctx:active_tournament'
REGISTRATION_KEY = 'ctx:registration_tournament'
PENDING_KEY = 'ctx:pending_counts'


def _cached(key, loader, ttl=CACHE_TTL):
    value = cache.get(key, _MISSING)
    if value is _MISSING:
        value = loader()
        cache.set(key, value, ttl)
    return value


def clear_tournament_cache():
    cache.delete_many([ACTIVE_KEY, REGISTRATION_KEY])


def app_settings(request):
    """Inject appearance settings into every template."""
    return {
        'appearance': getattr(request, 'appearance', None),
        'site_settings': SiteSettings.load(),
    }


def active_tournament(request):
    """Inject the currently active tournament (if any) into every template."""
    tournament = _cached(ACTIVE_KEY, lambda: (
        Tournament.objects
        .filter(status__in=[Tournament.Status.GROUP_STAGE, Tournament.Status.KNOCKOUT])
        .order_by('-year', '-edition')
        .first()
    ))
    return {'active_tournament': tournament}


def registration_tournament(request):
    """Inject the tournament currently open for registration (if any)."""
    tournament = _cached(REGISTRATION_KEY, lambda: (
        Tournament.objects
        .filter(status=Tournament.Status.REGISTRATION)
        .order_by('-year', '-edition')
        .first()
    ))
    return {
        'registration_open_tournament': tournament if (tournament and tournament.is_registration_open) else None,
    }


def pending_requests(request):
    """Count pending team registrations and user approvals for admins."""
    team_count = user_count = 0
    if request.user.is_authenticated and request.user.role in ('admin', 'organizer'):
        def load():
            from apps.accounts.models import User
            from apps.teams.models import Team
            return (
                Team.objects.filter(is_active=False).count(),
                User.objects.filter(is_active=False).count(),
            )
        team_count, user_count = _cached(PENDING_KEY, load, ttl=30)
    return {
        'pending_teams_count': team_count,
        'pending_users_count': user_count,
        'total_pending_count': team_count + user_count,
    }


def unread_notifications(request):
    """Inject the unread notifications for the current user (lazy: queried only if used)."""
    if not request.user.is_authenticated:
        return {}
    from apps.notifications.models import Notification

    def base_qs():
        return Notification.objects.filter(recipient=request.user, is_read=False)

    return {
        'unread_notifications': SimpleLazyObject(lambda: list(base_qs().order_by('-created_at')[:10])),
        'unread_notifications_count': SimpleLazyObject(lambda: base_qs().count()),
    }
