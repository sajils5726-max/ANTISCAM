import datetime
import random
from django.db import models
from django.contrib.auth.models import User

class CrimeCategory(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Complaint(models.Model):
    CRIME_CHOICES = [
        ('phishing', 'Phishing / Email Spoofing'),
        ('online_fraud', 'Online Fraud'),
        ('identity_theft', 'Identity Theft'),
        ('fake_website', 'Fake Website'),
        ('social_media_fraud', 'Social Media Fraud'),
        ('hacking', 'Hacking'),
        ('financial_fraud', 'Financial Fraud'),
        ('malware', 'Malware'),
        ('unauthorized_access', 'Unauthorized Access'),
        ('cyber_bullying', 'Cyber Bullying / Harassment'),
        ('cyber_extortion', 'Ransomware / Cyber Extortion'),
        ('crypto_scam', 'Cryptocurrency Scam'),
        ('data_breach', 'Data Breach / Leakage'),
        ('other', 'Other Cyber Crimes'),
    ]

    STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('under_review', 'Under Review'),
        ('assigned', 'Assigned'),
        ('investigation', 'Investigation'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]

    complaint_id = models.CharField(max_length=30, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='complaints')
    crime_type = models.CharField(max_length=50, choices=CRIME_CHOICES)
    crime_category = models.ForeignKey(CrimeCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='complaints')
    title = models.CharField(max_length=255)
    description = models.TextField()
    incident_date = models.DateTimeField()
    incident_location = models.CharField(max_length=255, blank=True, null=True)
    financial_loss = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='submitted')
    status_notes = models.TextField(blank=True, null=True)
    assigned_officer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'profile__role': 'officer'}, related_name='assigned_complaints')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.complaint_id:
            today_str = datetime.date.today().strftime('%Y%m%d')
            max_retries = 10
            for _ in range(max_retries):
                rand_num = random.randint(1000, 9999)
                new_id = f"ANTISCAM-{today_str}-{rand_num}"
                if not Complaint.objects.filter(complaint_id=new_id).exists():
                    self.complaint_id = new_id
                    break
            else:
                import uuid
                # Fallback to UUID-based ID if collisions are high
                self.complaint_id = f"ANTISCAM-{today_str}-{uuid.uuid4().hex[:4].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.complaint_id} - {self.title}"

class ComplaintHistory(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name='history')
    status = models.CharField(max_length=30, choices=Complaint.STATUS_CHOICES)
    notes = models.TextField(blank=True, null=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"History for {self.complaint.complaint_id} - {self.status}"

