from django.urls import path
from .views import download_evidence

urlpatterns = [
    path('download/<int:evidence_id>/', download_evidence, name='download_evidence'),
]
