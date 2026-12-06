import os
from django.db import models
from complaint.models import Complaint

class Evidence(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name='evidences')
    file = models.FileField(upload_to='evidence_files/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)

    @property
    def file_name(self):
        return os.path.basename(self.file.name)

    @property
    def file_extension(self):
        _, ext = os.path.splitext(self.file.name)
        return ext.lower()

    @property
    def file_size(self):
        try:
            return self.file.size
        except:
            return 0

    def __str__(self):
        return f"Evidence for {self.complaint.complaint_id} - {self.file_name}"

