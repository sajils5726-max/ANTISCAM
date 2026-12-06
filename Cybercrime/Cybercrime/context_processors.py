def notifications_processor(request):
    if request.user.is_authenticated:
        unread_notifications = request.user.notifications.filter(is_read=False)[:5]
        unread_count = request.user.notifications.filter(is_read=False).count()
        all_notifications = request.user.notifications.all()[:10]
        return {
            'unread_notifications': unread_notifications,
            'unread_notifications_count': unread_count,
            'all_notifications': all_notifications
        }
    return {
        'unread_notifications': [],
        'unread_notifications_count': 0,
        'all_notifications': []
    }
