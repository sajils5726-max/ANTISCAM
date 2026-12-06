from django.urls import path
from .views import submit_feedback, submit_general_feedback, feedback_history

urlpatterns = [
    path('submit/<str:complaint_id>/', submit_feedback, name='submit_feedback'),
    path('submit-general/', submit_general_feedback, name='submit_general_feedback'),
    path('history/', feedback_history, name='feedback_history'),
]
