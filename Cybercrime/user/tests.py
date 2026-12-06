from django.test import TestCase
from django.contrib.auth.models import User
from user.models import UserProfile

class UserAuthTest(TestCase):
    def setUp(self):
        self.username = "citizen_test"
        self.password = "Secr3tP@ss!"
        self.email = "test@cybercrime.gov"
        self.user = User.objects.create_user(
            username=self.username,
            password=self.password,
            email=self.email
        )

    def test_user_profile_signal_creation(self):
        # Verify that UserProfile was created automatically via post_save signal
        profile = self.user.profile
        self.assertIsNotNone(profile)
        self.assertEqual(profile.user, self.user)

    def test_user_profile_edit(self):
        profile = self.user.profile
        profile.phone_number = "1234567890"
        profile.address = "123 Cyber Lane"
        profile.id_proof_type = "Aadhaar Card"
        profile.id_proof_number = "1234-5678-9012"
        profile.save()
        
        self.assertEqual(self.user.profile.phone_number, "1234567890")
        self.assertEqual(self.user.profile.address, "123 Cyber Lane")
        self.assertEqual(self.user.profile.id_proof_type, "Aadhaar Card")
        self.assertEqual(self.user.profile.id_proof_number, "1234-5678-9012")
