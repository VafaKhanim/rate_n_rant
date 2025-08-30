def assign_badges_to_user(user):
    if user.role != 'user' or not hasattr(user, 'stats'):
        return

    from .models import Badge, UserBadge  # <<< buraya salınır

    badges = Badge.objects.filter(is_active=True)
    for badge in badges:
        if badge.can_be_awarded_to(user):
            UserBadge.objects.get_or_create(user=user, badge=badge)
        else:
            UserBadge.objects.filter(user=user, badge=badge).delete()
