from django.test import TestCase, Client
from django.urls import reverse
from datetime import date
from userprofile.models import CustomUser, PatientProfile, DoctorProfile
from booking.models import Booking
from dashboard_dokter.models import MedicalRecord
import logging

logger = logging.getLogger('dashboard_dokter')

class TestMemberikanDiagnosisOWASP(TestCase):
    def setUp(self):
        # Setup User Dokter
        self.doctor_user = CustomUser.objects.create_user(
            username='dokter1', password='passDokter123', user_type='doctor', email='dok1@mail.com'
        )
        self.doctor_profile = DoctorProfile.objects.create(
            user=self.doctor_user,
            speciality='Umum',
            medical_practice_license=1234567890123456,
            practice_days=["Monday"],
            start_time="09:00",
            end_time="15:00",
            age=35
        )

        # Setup User Dokter Lain
        self.other_doctor_user = CustomUser.objects.create_user(
            username='dokter2', password='passDokter456', user_type='doctor', email='dok2@mail.com'
        )
        self.other_doctor_profile = DoctorProfile.objects.create(
            user=self.other_doctor_user,
            speciality='Umum',
            medical_practice_license=1234567890123457,
            practice_days=["Tuesday"],
            start_time="10:00",
            end_time="16:00",
            age=36
        )

        # Setup User Pasien
        self.patient_user = CustomUser.objects.create_user(
            username='pasien1', password='passPasien123', user_type='patient', email='pasien@mail.com'
        )
        self.patient_profile = PatientProfile.objects.create(
            user=self.patient_user, height=160, weight=60, age=28, gender='female', nickname='Nira'
        )

        # Booking
        self.booking = Booking.objects.create(
            dokter=self.doctor_profile,
            pasien=self.patient_profile,
            tanggal=date.today(),
            jam="10:00",
            status="Menunggu"
        )

        self.client = Client()
        self.url = reverse("appointment_detail", args=[self.booking.id])

    def login_dokter(self):
        self.client.login(username='dokter1', password='passDokter123')

    # A01: Broken Access Control
    def test_access_control_other_doctor(self):
        self.client.login(username='dokter2', password='passDokter456')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 403)  # Forbidden

    # A02: Cryptographic Failures (Dummy check)
    def test_password_hashing_check(self):
        self.assertNotEqual(self.doctor_user.password, 'passDokter123')  # Password should be hashed

    # A03: Injection
    def test_input_sanitization(self):
        self.login_dokter()
        data = {
            'disease': "<script>alert('x')</script>",
            'summary': "Valid summary",
            'treatment': "Valid treatment"
        }
        response = self.client.post(self.url, data)
        self.assertContains(response, "hanya boleh berisi huruf")

    # A04: Insecure Design - akses tanpa login
    def test_unauthenticated_access(self):
        response = self.client.get(self.url)
        self.assertRedirects(response, f"/login/?next={self.url}")

    # A05: Security Misconfiguration - hanya POST diterima
    def test_invalid_method_put(self):
        self.login_dokter()
        response = self.client.put(self.url, content_type='application/json')
        self.assertEqual(response.status_code, 405)  # Method Not Allowed

    # A06: Vulnerable Components (Dummy check)
    def test_dummy_vulnerable_component(self):
        # Tidak bisa diuji langsung, hanya placeholder
        self.assertTrue(True)

    # A07: Identification and Authentication Failures - role pasien akses diagnosis
    def test_wrong_role_access(self):
        self.client.login(username='pasien1', password='passPasien123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 403)

    # A08: Software and Data Integrity Failures (Dummy check)
    def test_dummy_software_integrity(self):
        # Tidak relevan untuk form input diagnosis
        self.assertTrue(True)

    # A09: Security Logging and Monitoring Failures
    def test_illegal_access_logging(self):
        with self.assertLogs('dashboard_dokter', level='WARNING') as cm:
            self.client.login(username='dokter2', password='passDokter456')
            self.client.get(self.url)
        self.assertIn("Akses ilegal oleh user", cm.output[0])

    # A10: SSRF - Dummy Test
    def test_dummy_ssrf(self):
        # Tidak ada SSRF vector di use case ini
        self.assertTrue(True)


logger = logging.getLogger(__name__)

class TestLihatDetailAppointmentPasienOWASP(TestCase):
    def setUp(self):
        self.client = Client()

        # Setup user dokter dan pasien
        self.dokter = CustomUser.objects.create_user(
            username='dokter1', password='pass1234', user_type='doctor'
        )
        self.dokter_profile = DoctorProfile.objects.create(
            user=self.dokter,
            speciality='Spesialis Hati',
            medical_practice_license='1234567890123456',
            age=45
        )

        self.pasien = CustomUser.objects.create_user(
            username='pasien1', password='pass1234', user_type='patient'
        )
        self.pasien_profile = PatientProfile.objects.create(
            user=self.pasien,
            age=30,
            height=170,
            weight=60,
            gender='male',
            nickname='Namira'
        )

        self.booking = Booking.objects.create(
            dokter=self.dokter_profile,
            pasien=self.pasien_profile,
            tanggal=date.today(),
            jam="08:00",
            status="Menunggu"
        )

        self.detail_url = reverse("appointment_detail", args=[self.booking.id])

    def test_a01_broken_access_control(self):
        # Pasien login dan coba akses detail milik dokter
        self.client.login(username='pasien1', password='pass1234')
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 403)  # Harus forbidden

    def test_a03_injection_on_url(self):
        # Dokter login lalu coba akses dengan ID aneh (inject)
        self.client.login(username='dokter1', password='pass1234')
        response = self.client.get("/appointment/1%20OR%201%3D1/")
        self.assertIn(response.status_code, [404, 403])

    def test_a04_insecure_design_data_should_be_visible_only_to_related_doctor(self):
        # Buat dokter lain lalu login
        dokter2 = CustomUser.objects.create_user(
            username='dokter2', password='pass1234', user_type='doctor'
        )
        DoctorProfile.objects.create(user=dokter2, speciality='THT', medical_practice_license='999', age=40)

        self.client.login(username='dokter2', password='pass1234')
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 403)

    def test_a05_invalid_http_method(self):
        # Dokter login lalu akses pakai PATCH misalnya
        self.client.login(username='dokter1', password='pass1234')
        response = self.client.patch(self.detail_url)
        self.assertNotEqual(response.status_code, 200)

    def test_a07_authentication_required(self):
        # Tanpa login
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_a09_logging_illegal_access(self):
        # Login sebagai pasien & akses data dokter
        with self.assertLogs('dashboard_dokter.views', level='WARNING') as cm:
            self.client.login(username='pasien1', password='pass1234')
            self.client.get(self.detail_url)
        self.assertTrue(any("Akses ilegal" in message for message in cm.output))

    def test_diagnosis_form_displayed_if_not_filled(self):
        # Login sebagai dokter, form diagnosis belum diisi
        self.client.login(username='dokter1', password='pass1234')
        response = self.client.get(self.detail_url)
        self.assertContains(response, "form")
        self.assertContains(response, "name=\"disease\"")

    def test_diagnosis_form_not_editable_if_already_filled(self):
        self.booking.status = "Selesai"
        self.booking.save()

        # Tambahkan medical record dulu
        MedicalRecord.objects.create(
            booking=self.booking,
            disease="Hipertensi",
            summary="Pasien mengalami tekanan darah tinggi.",
            treatment="Amlodipine 5mg"
        )

        # Login sebagai dokter yang benar
        self.client.login(username='dokter1', password='pass1234')

        response = self.client.get(self.detail_url)

        # Pastikan form input-nya readonly
        self.assertContains(response, 'readonly', count=3)

        # Pastikan form input-nya readonly
        self.assertContains(response, 'readonly', count=3)

    def test_patient_data_displayed_correctly(self):
        self.client.login(username='dokter1', password='pass1234')
        response = self.client.get(self.detail_url)
        self.assertContains(response, self.pasien_profile.user.full_name)
        self.assertContains(response, str(self.pasien_profile.age))

    def test_non_integer_id_handling(self):
        self.client.login(username='dokter1', password='pass1234')
        response = self.client.get("/appointment/abc/")
        self.assertEqual(response.status_code, 404)  # ID harus int


class DashboardDokterOWASPTest(TestCase):
    def setUp(self):
        self.client = Client()

        # Setup user dokter dan pasien
        self.dokter_user = CustomUser.objects.create_user(
            username='dokter1', password='pass1234', user_type='doctor'
        )
        self.dokter_profile = DoctorProfile.objects.create(
            user=self.dokter_user,
            speciality='Spesialis Jantung',
            medical_practice_license='1234567890123456',
            age=40
        )

        self.pasien_user = CustomUser.objects.create_user(
            username='pasien1', password='pass1234', user_type='patient'
        )
        self.pasien_profile = PatientProfile.objects.create(
            user=self.pasien_user,
            age=30,
            height=170,
            weight=60,
            gender='male',
            nickname='Namira'
        )

        self.booking = Booking.objects.create(
            dokter=self.dokter_profile,
            pasien=self.pasien_profile,
            tanggal=date.today(),
            jam='09:00',
            status='Menunggu'
        )

        self.dashboard_url = reverse('dashboard_dokter')

    # A01 - Broken Access Control
    def test_dashboard_access_control(self):
        response = self.client.get(self.dashboard_url)
        self.assertEqual(response.status_code, 302)  # redirect to login

        self.client.login(username='dokter1', password='pass1234')
        response = self.client.get(self.dashboard_url)
        self.assertEqual(response.status_code, 200)

    # A02 - Cryptographic Failures (simulasi penggunaan data sensitif)
    def test_dashboard_no_sensitive_data_leak(self):
        self.client.login(username='dokter1', password='pass1234')
        response = self.client.get(self.dashboard_url)
        self.assertNotContains(response, self.pasien_user.password)

    # A03 - Injection (XSS via full_name pasien)
    def test_xss_in_patient_name(self):
        self.pasien_user.full_name = '<script>alert("XSS")</script>'
        self.pasien_user.save()
        self.client.login(username='dokter1', password='pass1234')
        response = self.client.get(self.dashboard_url)
        self.assertNotContains(response, '<script>alert("XSS")</script>')

    # A04 - Insecure Design (test UI tetap aman saat data kosong)
    def test_dashboard_with_no_appointments(self):
        Booking.objects.all().delete()
        self.client.login(username='dokter1', password='pass1234')
        response = self.client.get(self.dashboard_url)
        self.assertContains(response, 'No appointments found')


    # A06 - Vulnerable Components (test render tetap berjalan walau MedicalRecord kosong)
    def test_dashboard_safe_when_medicalrecord_missing(self):
        self.client.login(username='dokter1', password='pass1234')
        response = self.client.get(self.dashboard_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'In Progress')


    # A08 - Software and Data Integrity Failures (template tidak load file eksternal tidak valid)
    def test_dashboard_does_not_include_unsafe_scripts(self):
        self.client.login(username='dokter1', password='pass1234')
        response = self.client.get(self.dashboard_url)
        self.assertNotContains(response, '<script src="http://evil.com/malware.js"></script>')
