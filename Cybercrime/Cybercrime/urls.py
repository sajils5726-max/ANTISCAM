from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from user.views import home_view, about_view

urlpatterns = [
    path('', home_view, name='home'),
    path('about/', about_view, name='about'),
    path('django-admin/', admin.site.urls),
    path('user/', include('user.urls')),
    path('complaint/', include('complaint.urls')),
    path('evidence/', include('evidence.urls')),
    path('feedback/', include('feedback.urls')),
    path('notification/', include('notification.urls')),
    path('cyber-admin/', include('cyber_admin.urls')),
    path('cyber-officer/', include('cyber_officer.urls')),
]

