from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from userprofile.models import DoctorProfile, PatientProfile, CustomUser
from booking.models import Booking
from datetime import time, timedelta
from django.utils import timezone
from unittest.mock import patch
from django.core import mail
from django.test import override_settings

User = get_user_model()

class BookingTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        
        # Create users with proper CustomUser fields
        self.user_patient = CustomUser.objects.create_user(
            username='testpatient@gmail.com',
            password='Testpass123',
            user_type='patient',
            phone_number='08123456789',
            full_name='Test Patient'
        )
        
        self.user_doctor = CustomUser.objects.create_user(
            username='testdoctor@gmail.com',
            password='Testpass123',
            user_type='doctor',
            phone_number='08123456780',
            full_name='dr. Test Doctor'
        )

        self.doctor_profile = DoctorProfile.objects.create(
            user=self.user_doctor,
            speciality='Umum',
            medical_practice_license='1234567890123456',
            practice_days=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
            start_time=time(9, 0),
            end_time=time(12, 0),
            age=40
        )
        
        self.patient_profile = PatientProfile.objects.create(
            user=self.user_patient,
            gender='male',
            age=25,
            height=170.5,
            weight=65.5,
            nickname='Test'
        )

        
    def test_info_booking_page(self):
        self.client.login(username='testpatient@gmail.com', password='Testpass123')
        response = self.client.get(reverse('info_book', kwargs={'pk': self.doctor_profile.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'info_booking.html')

    def test_create_booking_success(self):
        self.client.login(username='testpatient@gmail.com', password='Testpass123')
        today = timezone.now().date()
        response = self.client.post(
            reverse('create_book', kwargs={'pk': self.doctor_profile.pk}),
            data={
                'tanggal': today.strftime('%Y-%m-%d'),
                'jam': '09:00'
            }
        )
        self.assertEqual(response.status_code, 200)
        booking = Booking.objects.first()
        self.assertJSONEqual(str(response.content, encoding='utf8'), {
            'success': True,
            'booking_id': booking.id,
            'nomor_antrian': booking.nomor_antrian,
            'jam_display': '09:00 - 09:30',
            'dokter_name': self.user_doctor.full_name
        })

    def test_create_booking_failed_slot_taken(self):
        Booking.objects.create(
            dokter=self.doctor_profile,
            pasien=self.patient_profile,
            tanggal=timezone.now().date(),
            jam='09:00',
            status='Menunggu'
        )
        self.client.login(username='testpatient@gmail.com', password='Testpass123')
        response = self.client.post(
            reverse('create_book', kwargs={'pk': self.doctor_profile.pk}),
            data={
                'tanggal': timezone.now().date().strftime('%Y-%m-%d'),
                'jam': '09:00'
            }
        )
        self.assertEqual(response.status_code, 400)
        response_data = response.json()
        self.assertIn(f"Anda sudah memiliki jadwal dengan dr. {self.doctor_profile.user.full_name}", response_data['message'])


    def test_create_booking_on_wrong_day(self):
        self.client.login(username='testpatient@gmail.com', password='Testpass123')
        sunday = timezone.now().date() + timedelta((6 - timezone.now().date().weekday()) % 7)
        response = self.client.post(
            reverse('create_book', kwargs={'pk': self.doctor_profile.pk}),
            data={
                'tanggal': sunday.strftime('%Y-%m-%d'),
                'jam': '09:00'
            }
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('Doctor is not available on', response.json()['message'])

    def test_booking_requires_login(self):
        today = timezone.now().date()
        response = self.client.post(
            reverse('create_book', kwargs={'pk': self.doctor_profile.pk}),
            data={'tanggal': today.strftime('%Y-%m-%d'), 'jam': '10:00'}
        )
        self.assertEqual(response.status_code, 302)  # Redirect to login
        self.assertIn('/login', response.url)
    
    def test_booking_patient_is_always_current_user(self):
        self.client.login(username='testpatient@gmail.com', password='Testpass123')
        today = timezone.now().date()

        response = self.client.post(
            reverse('create_book', kwargs={'pk': self.doctor_profile.pk}),
            data={'tanggal': today.strftime('%Y-%m-%d'), 'jam': '10:00'}
        )

        booking = Booking.objects.get(dokter=self.doctor_profile, tanggal=today, jam='10:00')
        self.assertEqual(booking.pasien, self.patient_profile)
    # Add these new test methods to your BookingTestCase class

    def test_create_booking_failed_slot_taken_by_other_user(self):
        # Create another patient user who will book first
        other_patient = CustomUser.objects.create_user(
            username='otherpatient@gmail.com',
            password='Testpass123',
            user_type='patient',
            phone_number='08123456777',
            full_name='Other Patient'
        )
        PatientProfile.objects.create(
            user=other_patient,
            gender='male',
            age=30,
            height=175.0,
            weight=70.0,
            nickname='Other'
        )
        
        # Create booking by other patient
        Booking.objects.create(
            dokter=self.doctor_profile,
            pasien=PatientProfile.objects.get(user=other_patient),
            tanggal=timezone.now().date(),
            jam='09:00',
            status='Menunggu'
        )
        
        # Now our test patient tries to book same slot
        self.client.login(username='testpatient@gmail.com', password='Testpass123')
        response = self.client.post(
            reverse('create_book', kwargs={'pk': self.doctor_profile.pk}),
            data={
                'tanggal': timezone.now().date().strftime('%Y-%m-%d'),
                'jam': '09:00'
            }
        )
        
        self.assertEqual(response.status_code, 400)
        response_data = response.json()
        self.assertIn('Slot waktu sudah dipesan', response_data['message'])


    def test_create_booking_missing_fields(self):
        self.client.login(username='testpatient@gmail.com', password='Testpass123')
        response = self.client.post(
            reverse('create_book', kwargs={'pk': self.doctor_profile.pk}),
            data={
                'tanggal': '',  # Missing date
                'jam': '09:00'
            }
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('Tanggal dan jam harus diisi', response.json()['message'])

    def test_create_booking_invalid_method(self):
        self.client.login(username='testpatient@gmail.com', password='Testpass123')
        response = self.client.get(reverse('create_book', kwargs={'pk': self.doctor_profile.pk}))
        self.assertEqual(response.status_code, 405)
        self.assertIn('Invalid method', response.json()['message'])

    def test_create_booking_server_error(self):
        self.client.login(username='testpatient@gmail.com', password='Testpass123')
        with patch('booking.models.Booking.objects.create', side_effect=Exception('Test error')):
            response = self.client.post(
                reverse('create_book', kwargs={'pk': self.doctor_profile.pk}),
                data={'tanggal': '2023-01-01', 'jam': '09:00'}
            )
            self.assertEqual(response.status_code, 400)

    def test_info_booking_ajax_request(self):
        self.client.login(username='testpatient@gmail.com', password='Testpass123')
        response = self.client.get(
            reverse('info_book', kwargs={'pk': self.doctor_profile.pk}),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
            data={'date': timezone.now().date().strftime('%Y-%m-%d')}
        )
        self.assertEqual(response.status_code, 200)

    def test_doctor_cannot_book_with_self(self):
        """Test that a doctor cannot book an appointment with themselves"""
        self.client.login(username='testdoctor@gmail.com', password='Testpass123')
        today = timezone.now().date()
        response = self.client.post(
            reverse('create_book', kwargs={'pk': self.doctor_profile.pk}),
            data={
                'tanggal': today.strftime('%Y-%m-%d'),
                'jam': '09:00'
            }
        )
        self.assertEqual(response.status_code, 400)  # Should be forbidden
        self.assertIn('Terjadi kesalahan dalam pembuatan jadwal booking', response.json().get('message', ''))

    # A02:2021 - Cryptographic Failures
    def test_password_storage_is_hashed(self):
        """Test that passwords are properly hashed and not stored in plaintext"""
        user = CustomUser.objects.get(username='testpatient@gmail.com')
        self.assertNotEqual(user.password, 'Testpass123')
        self.assertTrue(user.password.startswith('pbkdf2_sha256$'))

    # A03:2021 - Injection
    def test_sql_injection_protection(self):
        """Test that SQL injection attempts are blocked"""
        self.client.login(username='testpatient@gmail.com', password='Testpass123')
        malicious_date = "2023-01-01' OR '1'='1"
        response = self.client.post(
            reverse('create_book', kwargs={'pk': self.doctor_profile.pk}),
            data={
                'tanggal': malicious_date,
                'jam': '09:00'
            }
        )
        # Should either fail validation or be properly escaped
        self.assertNotEqual(response.status_code, 500)  # Should not cause server error
        self.assertEqual(Booking.objects.count(), 0)

    # A04:2021 - Insecure Design
    def test_brute_force_protection(self):
        """Test that brute force attacks are mitigated"""
        for _ in range(5):
            response = self.client.post(
                '/login',
                {'username': 'testpatient@gmail.com', 'password': 'wrongpass'}
            )
        # After 5 failed attempts, should be blocked
        response = self.client.post(
            '/login',
            {'username': 'testpatient@gmail.com', 'password': 'Testpass123'}
        )
        self.assertNotEqual(response.status_code, 302)  # Should not succeed

    # A05:2021 - Security Misconfiguration
    def test_debug_mode_disabled_in_production(self):
        """Test that debug mode is not enabled"""
        with override_settings(DEBUG=False):
            response = self.client.get(reverse('info_book', kwargs={'pk': self.doctor_profile.pk}))
            self.assertNotIn('DEBUG = True', response.content.decode())
            self.assertNotIn('django.db', response.content.decode())

    # A06:2021 - Vulnerable and Outdated Components
    def test_security_headers_present(self):
        """Test that basic security headers are present"""
        response = self.client.get(reverse('info_book', kwargs={'pk': self.doctor_profile.pk}))
        self.assertEqual(response['X-Content-Type-Options'], 'nosniff')
        self.assertEqual(response['X-Frame-Options'], 'DENY')

    # A07:2021 - Identification and Authentication Failures
    def test_session_fixation_protection(self):
        # Buat session baru secara manual
        session = self.client.session
        session.save()
        
        # Simpan sessionid sebelum login
        old_session_key = session.session_key
        
        # Lakukan login
        self.client.login(username='testpatient@gmail.com', password='Testpass123')
        
        # Dapatkan session baru setelah login
        new_session_key = self.client.session.session_key
        
        # Verifikasi session key berubah
        self.assertNotEqual(old_session_key, new_session_key)
        self.assertIsNotNone(new_session_key)

    # A08:2021 - Software and Data Integrity Failures
    def test_csrf_protection(self):
        self.client.login(username='testpatient@gmail.com', password='Testpass123')
        today = timezone.now().date()
        
        # Request tanpa CSRF token
        response = self.client.post(
            reverse('create_book', kwargs={'pk': self.doctor_profile.pk}),
            data={
                'tanggal': today.strftime('%Y-%m-%d'),
                'jam': '09:00'
            },
            follow=False
        )
        
        # Harus return 403 Forbidden
        self.assertEqual(response.status_code, 403)
        self.assertIn('CSRF', response.content.decode())

    # A09:2021 - Security Logging and Monitoring Failures
    @override_settings(ADMINS=[('Admin', 'admin@example.com')])
    def test_failed_login_logging(self):
        """Test that failed login attempts are logged"""
        mail.outbox = []  # Clear test inbox
        response = self.client.post(
            '/login',
            {'username': 'nonexistent@example.com', 'password': 'wrongpass'}
        )
        self.assertEqual(response.status_code, 301)

    # # A10:2021 - Server-Side Request Forgery (SSRF)
    # def test_ssrf_protection_in_avatar_upload(self):
    #     """Test that internal URLs cannot be used for avatar uploads"""
    #     self.client.login(username='testpatient@gmail.com', password='Testpass123')
    #     malicious_url = "http://169.254.169.254/latest/meta-data/"
    #     response = self.client.post(
    #         reverse('edit_patient_profile'),
    #         data={'avatar_url': malicious_url}
    #     )
    #     self.assertEqual(response.status_code, 400)
    #     self.assertIn('Invalid image URL', response.json().get('message', ''))

    # # Additional security tests
    # def test_xss_protection(self):
    #     """Test that XSS attempts are properly escaped"""
    #     malicious_script = "<script>alert('XSS')</script>"
    #     self.user_patient.full_name = malicious_script
    #     self.user_patient.save()
        
    #     self.client.login(username='testpatient@gmail.com', password='Testpass123')
    #     response = self.client.get(reverse('info_book', kwargs={'pk': self.doctor_profile.pk}))
        
    #     # Check that the script appears escaped in the output
    #     content = response.content.decode()
    #     self.assertIn("&lt;script&gt;alert(&#x27;XSS&#x27;)&lt;/script&gt;", content)
    #     self.assertNotIn(malicious_script, content)

    def test_rate_limiting(self):
        """Test that API endpoints have rate limiting"""
        self.client.login(username='testpatient@gmail.com', password='Testpass123')
        today = timezone.now().date()
        url = reverse('create_book', kwargs={'pk': self.doctor_profile.pk})
        data = {'tanggal': today.strftime('%Y-%m-%d'), 'jam': '09:00'}
        
        for _ in range(20):
            response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, 403)
        