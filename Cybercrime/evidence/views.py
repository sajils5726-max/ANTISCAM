import os
from django.conf import settings
from django.http import Http404, HttpResponseForbidden, FileResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from .models import Evidence

@login_required
def download_evidence(request, evidence_id):
    evidence = get_object_or_404(Evidence, id=evidence_id)
    
    # Secure validation: Check owner or administrative status
    if not (request.user.is_staff or request.user.is_superuser or evidence.complaint.user == request.user):
        return HttpResponseForbidden("Access Denied: You do not have permissions to access this evidence.")

    file_path = evidence.file.path
    if not os.path.exists(file_path):
        raise Http404("Evidence file does not exist on disk.")

    response = FileResponse(open(file_path, 'rb'))
    response['Content-Disposition'] = f'inline; filename="{evidence.file_name}"'
    return response
