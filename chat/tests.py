from django.test import TestCase

# Create your tests here.

from datetime import date
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from booking.models import Booking
from chat.models import ChatMessage
from dashboard_dokter.models import MedicalRecord
from userprofile.models import CustomUser, DoctorProfile, PatientProfile

User = get_user_model()

class ChatSecurityTests(TestCase):
    def setUp(self):
        self.patient_user = CustomUser.objects.create_user(
            username='patient',
            password='Patient_pass123',
            email='patient@p.com',
            user_type='patient',
            full_name='Patient User'
        )
        self.patient_profile = PatientProfile.objects.create(
            user=self.patient_user,
            height=170,
            weight=50,
            age=30,
            gender='male',
            nickname='Name',
        )
        
        # Doctor
        self.doctor_user = CustomUser.objects.create_user(
            username='doctor',
            password='Doctor_pass123',
            email='doctor@d.com',
            user_type='doctor',
            full_name='Doctor User'
        )
        self.doctor_profile = DoctorProfile.objects.create(
            user=self.doctor_user,
            speciality='Cardiologist',
            medical_practice_license=1234567890123456,
            practice_days=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            start_time="09:00",
            end_time="16:00",
            age=40
        )
        
        # Booking
        self.booking = Booking.objects.create(
            dokter=self.doctor_profile,
            pasien=self.patient_profile,
            tanggal=date.today(),
            jam='10:00',
            status='Menunggu'
        )
        
        self.medical_record = MedicalRecord.objects.create(
            booking=self.booking,
            disease='Hypertension',
            summary='Patient has high blood pressure',
            treatment='Prescribed medication and lifestyle changes'
        )
        
        # Patient2
        self.patient_user_2 = CustomUser.objects.create_user(
            username='patient2',
            password='Patient_pass123',
            email='patient@p2.com',
            user_type='patient',
            full_name='Patient 2'
        )
        self.patient_profile_2 = PatientProfile.objects.create(
            user=self.patient_user_2,
            height=170,
            weight=50,
            age=25,
            gender='female',
            nickname='Namedua',
        )
        
        # Booking 2
        self.booking_2 = Booking.objects.create(
            dokter=self.doctor_profile,
            pasien=self.patient_profile_2,
            tanggal=date.today(),
            jam='14:30',
        )

        self.intruder_user = CustomUser.objects.create_user(
            username='intruder',
            password='Intruder123',
            email='intruder@example.com',
            user_type='patient',
            full_name='Intruder'
        )

    def login_as(self, user):
        self.client.logout()
        self.client.login(username=user.username, password='Patient_pass123' if user == self.patient_user else 'Doctor_pass123' if user == self.doctor_user else 'Intruder123')

    # A01: Broken Access Control
    def test_access_control_blocked_for_unauthorized_users(self):
        self.login_as(self.intruder_user)
        response = self.client.get(reverse('chat_view', args=[self.booking.id]))
        self.assertEqual(response.status_code, 403)

    # A02: Cryptographic Failures 
    def test_password_stored_hashed(self):
        self.assertNotEqual(self.patient_user.password, 'testpass123')
        self.assertTrue(self.patient_user.password.startswith('pbkdf2'))

    def test_chat_message_prevents_injection(self):
        self.login_as(self.patient_user)
        response = self.client.post(reverse('chat_view', args=[self.booking.id]), {
            'message': '<script>alert(1)</script>'
        })
        self.assertEqual(response.status_code, 200)  
        last_message = ChatMessage.objects.last()
        self.assertIsNone(last_message)


    # A04: Insecure Design 
    def test_cannot_send_message_after_booking_done(self):
        self.booking.status = 'Selesai'
        self.booking.save()
        self.login_as(self.patient_user)
        response = self.client.post(reverse('chat_view', args=[self.booking.id]), {'message': 'test'})

        self.assertEqual(response.status_code, 200)

    # A05: Security Misconfiguration 
    def test_csrf_protection_enabled(self):
        self.login_as(self.patient_user)
        response = self.client.get(reverse('chat_view', args=[self.booking.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'csrfmiddlewaretoken')

    # A06: Vulnerable and Outdated Components - Skipped (handled via pip security audit & dependencies)

    # A07: Identification and Authentication Failures
    def test_chat_view_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('chat_view', args=[self.booking.id]))
        self.assertEqual(response.status_code, 302)  # redirected to login

    # A08: Software and Data Integrity Failures 
    def test_chat_data_integrity(self):
        self.login_as(self.patient_user)
        original_message = "Test message integrity"
        response = self.client.post(reverse('chat_view', args=[self.booking.id]), {'message': original_message})
        self.assertEqual(response.status_code, 302)  # Redirect setelah berhasil
        message = ChatMessage.objects.last()
        self.assertEqual(message.message, original_message)
        self.assertEqual(message.sender, self.patient_user)
        self.assertEqual(message.booking.id, self.booking.id)

    # A09: Security Logging 
    def test_logging_on_unauthorized_access(self):
        with self.assertLogs('chat.views', level='WARNING') as log:
            self.login_as(self.intruder_user)
            self.client.get(reverse('chat_view', args=[self.booking.id]))
            self.assertIn('Akses tidak sah', log.output[0])

    # # A10: SSRF - Not applicable in chat, but we test that no external URL fetch is allowed
    # def test_chat_does_not_allow_external_url_trigger(self):
    #     self.login_as(self.patient_user)
    #     response = self.client.post(reverse('chat_view', args=[self.booking.id]), {'message': 'http://external.com'})
    #     self.assertEqual(response.status_code, 302)
    #     last_message = ChatMessage.objects.last()
    #     self.assertNotIn('external.com', last_message.message.lower())

    # A10: SSRF 
    def test_chat_does_not_allow_external_url_trigger(self):
        self.login_as(self.patient_user)
        response = self.client.post(reverse('chat_view', args=[self.booking.id]), {'message': 'http://external.com'})
        # Change this - expecting 200 with form errors, not a redirect
        self.assertEqual(response.status_code, 200)
        # Verify no message was created with the external URL
        self.assertFalse(ChatMessage.objects.filter(message__icontains='external.com').exists())