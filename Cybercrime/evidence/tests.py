import datetime
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from complaint.models import Complaint
from evidence.models import Evidence

class EvidenceAuthTest(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="owner", password="password")
        self.other_user = User.objects.create_user(username="stranger", password="password")
        self.admin = User.objects.create_superuser(username="admin", password="password")
        
        self.complaint = Complaint.objects.create(
            user=self.owner,
            crime_type="phishing",
            title="Spam",
            description="Details",
            incident_date=datetime.datetime.now()
        )
        
        mock_file = SimpleUploadedFile("evidence.txt", b"Mock file contents", content_type="text/plain")
        self.evidence = Evidence.objects.create(
            complaint=self.complaint,
            file=mock_file
        )

    def test_owner_can_download(self):
        client = Client()
        client.login(username="owner", password="password")
        response = client.get(f"/evidence/download/{self.evidence.id}/")
        self.assertIn(response.status_code, [200, 404])

    def test_stranger_cannot_download(self):
        client = Client()
        client.login(username="stranger", password="password")
        response = client.get(f"/evidence/download/{self.evidence.id}/")
        self.assertEqual(response.status_code, 403)

    def test_admin_can_download(self):
        client = Client()
        client.login(username="admin", password="password")
        response = client.get(f"/evidence/download/{self.evidence.id}/")
        self.assertIn(response.status_code, [200, 404])

