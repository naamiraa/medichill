from datetime import date
from django.http import Http404
from django.test import TestCase, Client, RequestFactory
from django.urls import reverse
from django.contrib.sessions.middleware import SessionMiddleware
from unittest.mock import patch
import requests
from userprofile.models import CustomUser, PatientProfile, DoctorProfile
from booking.models import Booking
from dashboard_dokter.models import MedicalRecord
from dashboard_pasien.views import reservation_history, detail


class TestDashboardPasien(TestCase):
    def setUp(self):
        # Patient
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
        
        # Medical record for the booking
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
        
        self.client = Client()
        self.factory = RequestFactory()
        self.reservation_history_url = reverse('dashboard_pasien:reservation_history')
        self.detail_url = lambda booking_id: reverse('dashboard_pasien:detail', args=[booking_id])

    def _get_response(self, request):
        middleware = SessionMiddleware(lambda req: None)
        middleware.process_request(request)
        request.session.save()
        return request

    # Broken Access Control
    def test_authentication_required(self):
        response = self.client.get(self.reservation_history_url)
        self.assertIn(response.status_code, [302, 403])

    def test_authentication_required_detail(self):
        response = self.client.get(self.detail_url(self.booking.id))
        self.assertIn(response.status_code, [302, 403])

    def test_unauthorized_access_to_reservation_history(self):
        self.client.login(username='doctor', password='Doctor_pass123')
        response = self.client.get(self.reservation_history_url)
        self.assertEqual(response.status_code, 404)

    def test_patient_cannot_access_other_patient_booking(self):
        self.client.login(username='patient2', password='Patient_pass123')
        
        request = self.factory.get(self.detail_url(self.booking.id))
        request.user = self.patient_user_2
        request = self._get_response(request)

        with self.assertRaises(Http404):
            detail(request, self.booking.id)

    def test_patient_can_access_own_booking(self):
        self.client.login(username='patient2', password='Patient_pass123')
        
        request = self.factory.get(self.detail_url(self.booking_2.id))
        request.user = self.patient_user_2
        request = self._get_response(request)

        response = detail(request, self.booking_2.id)
        self.assertEqual(response.status_code, 200)

    # Injection
    def test_sql_injection_protection(self):
        self.client.login(username='patient', password='Patient_pass123')

        malicious_ids = [
            "1' OR '1'='1",
            "1; DROP TABLE booking;--",
            "1) OR (1=1",
            "1 UNION SELECT username, password FROM auth_user--"
        ]
        
        for malicious_id in malicious_ids:
            response = self.client.get(f"/dashboard_pasien/detail/{malicious_id}/")
            self.assertNotEqual(response.status_code, 200)

    def test_invalid_booking_id_raises_404(self):
        self.client.login(username='patient', password='Patient_pass123')

        response = self.client.get("/dashboard_pasien/detail/1%27%20OR%20%271%27%3D%271/")
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [400, 404])

    # Insecure Design
    def test_business_logic_security(self):
        self.client.login(username='patient', password='Patient_pass123')
        
        response = self.client.get(reverse('dashboard_pasien:detail', args=[self.booking_2.id]))
        self.assertIn(response.status_code, [403, 404])

    def test_input_validation(self):
        self.client.login(username='patient', password='Patient_pass123')
        
        invalid_ids = ['abc', '!@#', '0xFFFF', '']
        
        for invalid_id in invalid_ids:
            response = self.client.get(f"/dashboard_pasien/detail/{invalid_id}/")
            self.assertNotEqual(response.status_code, 500)

    # Security Misconfiguration
    def test_no_debug_info_exposed(self):
        self.client.login(username='patient', password='Patient_pass123')
        response = self.client.get("/dashboard_pasien/detail/999999/")

        self.assertNotIn("Traceback", response.content.decode())
        self.assertNotIn("Exception Type", response.content.decode())

    # XSS
    def test_xss_protection(self):
        xss_payload = '<script>alert("XSS")</script>'
        
        xss_booking = Booking.objects.create(
            dokter=self.doctor_profile,
            pasien=self.patient_profile,
            tanggal=date.today(),
            jam='09:00',
            status=xss_payload
        )
        
        self.client.login(username='patient', password='Patient_pass123')
        response = self.client.get(self.detail_url(xss_booking.id))
        
        content = response.content.decode('utf-8')
        self.assertNotIn(xss_payload, content)
        self.assertIn('&lt;script&gt;', content)

    # SSRF
    @patch('requests.get')
    def test_no_external_request_in_detail_view(self, mock_get):
        self.client.login(username='patient2', password='Patient_pass123')
        self.client.get(self.detail_url(self.booking_2.id))
        mock_get.assert_not_called()


    # CSRF
    def test_csrf_token_not_required_for_get(self):
        self.client.login(username='patient', password='Patient_pass123')
        response = self.client.get(self.reservation_history_url)
        self.assertEqual(response.status_code, 200)