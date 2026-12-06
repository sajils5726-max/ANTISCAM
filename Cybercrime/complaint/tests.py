import datetime
from django.test import TestCase
from django.contrib.auth.models import User
from complaint.models import Complaint

class ComplaintModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="test_reporter", password="password")
        self.complaint = Complaint.objects.create(
            user=self.user,
            crime_type="phishing",
            title="Suspicious Bank Email",
            description="Received an email asking for credit card details.",
            incident_date=datetime.datetime.now()
        )

    def test_complaint_id_generation(self):
        # Verify complaint_id starts with ANTISCAM-
        self.assertTrue(self.complaint.complaint_id.startswith("ANTISCAM-"))
        # Verify complaint_id contains current year/month/date
        today_str = datetime.date.today().strftime('%Y%m%d')
        self.assertIn(today_str, self.complaint.complaint_id)

    def test_default_status_is_pending(self):
        self.assertEqual(self.complaint.status, 'pending')

