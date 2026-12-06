from django.urls import path
from .views import submit_complaint, complaint_detail, complaint_history

urlpatterns = [
    path('submit/', submit_complaint, name='submit_complaint'),
    path('detail/<str:complaint_id>/', complaint_detail, name='complaint_detail'),
    path('history/', complaint_history, name='complaint_history'),
]
