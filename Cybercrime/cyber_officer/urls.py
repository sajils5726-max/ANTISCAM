from django.urls import path
from .views import (
    officer_login, officer_logout, officer_dashboard, officer_complaint_detail
)

app_name = 'cyber_officer'

urlpatterns = [
    path('login/', officer_login, name='officer_login'),
    path('logout/', officer_logout, name='officer_logout'),
    path('dashboard/', officer_dashboard, name='officer_dashboard'),
    path('complaint/<str:complaint_id>/', officer_complaint_detail, name='officer_complaint_detail'),
]
