from django.urls import path
from .views import (
    admin_dashboard, admin_complaint_list, admin_complaint_detail,
    toggle_evidence_verification, admin_feedback_report,
    admin_user_list, admin_user_toggle,
    admin_category_list, admin_category_add, admin_category_edit, admin_category_toggle,
    admin_officer_list, admin_officer_add, admin_officer_edit, admin_officer_toggle,
    admin_reports, admin_monitoring
)

urlpatterns = [
    path('dashboard/', admin_dashboard, name='admin_dashboard'),
    path('complaints/', admin_complaint_list, name='admin_complaint_list'),
    path('complaints/<str:complaint_id>/', admin_complaint_detail, name='admin_complaint_detail'),
    path('evidence/toggle/<int:evidence_id>/', toggle_evidence_verification, name='toggle_evidence_verification'),
    path('feedback/', admin_feedback_report, name='admin_feedback_report'),
    
    path('users/', admin_user_list, name='admin_user_list'),
    path('users/toggle/<int:user_id>/', admin_user_toggle, name='admin_user_toggle'),
    
    path('categories/', admin_category_list, name='admin_category_list'),
    path('categories/add/', admin_category_add, name='admin_category_add'),
    path('categories/edit/<int:category_id>/', admin_category_edit, name='admin_category_edit'),
    path('categories/toggle/<int:category_id>/', admin_category_toggle, name='admin_category_toggle'),
    
    path('officers/', admin_officer_list, name='admin_officer_list'),
    path('officers/add/', admin_officer_add, name='admin_officer_add'),
    path('officers/edit/<int:user_id>/', admin_officer_edit, name='admin_officer_edit'),
    path('officers/toggle/<int:user_id>/', admin_officer_toggle, name='admin_officer_toggle'),
    
    path('reports/', admin_reports, name='admin_reports'),
    path('monitoring/', admin_monitoring, name='admin_monitoring'),
]
