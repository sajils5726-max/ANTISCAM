from django.urls import path
from .views import mark_read, mark_all_read

urlpatterns = [
    path('read/<int:notification_id>/', mark_read, name='mark_notification_read'),
    path('read-all/', mark_all_read, name='mark_all_notifications_read'),
]
