from django.urls import path
from .views import (
    login_view, register_view, logout_view, dashboard_view, profile_view, 
    change_password_view, officer_dashboard, officer_complaint_detail
)

urlpatterns = [
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('profile/', profile_view, name='profile'),
    path('profile/change-password/', change_password_view, name='change_password'),
    path('officer/dashboard/', officer_dashboard, name='officer_dashboard'),
    path('officer/complaint/<str:complaint_id>/', officer_complaint_detail, name='officer_complaint_detail'),
]
