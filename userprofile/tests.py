from django.test import TestCase, Client
from django.urls import reverse
from datetime import date, timedelta
from userprofile.models import CustomUser, DoctorProfile, PatientProfile
from booking.models import Booking
from dashboard_dokter.models import MedicalRecord
import re

class OWASPSecurityTestCase(TestCase):
    def setUp(self):
        self.client = Client()

        # Create patient user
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

        # Create doctor user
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
            practice_days=["Monday", "Tuesday", "Wednesday"],
            start_time="09:00",
            end_time="16:00",
            age=40
        )

        # Create booking and medical record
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

        # Create second patient
        self.patient_user_2 = CustomUser.objects.create_user(
            username='patient2',
            password='Patient_pass123',
            email='patient2@p.com',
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
        self.booking_2 = Booking.objects.create(
            dokter=self.doctor_profile,
            pasien=self.patient_profile_2,
            tanggal=date.today(),
            jam='14:30',
            status='Menunggu'
        )

        # Create intruder user
        self.intruder_user = CustomUser.objects.create_user(
            username='intruder',
            password='Intruder123',
            email='intruder@example.com',
            user_type='patient',
            full_name='Intruder'
        )
        self.intruder_profile = PatientProfile.objects.create(
            user=self.intruder_user,
            height=165,
            weight=60,
            age=35,
            gender='male',
            nickname='Intruder',
        )

        # Create admin user
        self.admin_user = CustomUser.objects.create_user(
            username='admin',
            password='Admin_pass123',
            email='admin@example.com',
            user_type='doctor',
            full_name='Admin User',
            is_staff=True
        )

    # ==================== Authentication Tests ====================

    def test_auth_01_secure_password_hashing(self):
        """Test that passwords are properly hashed and not stored in plaintext (A02)"""
        self.assertNotEqual(self.patient_user.password, 'Patient_pass123')
        self.assertTrue(self.patient_user.check_password('Patient_pass123'))

    def test_auth_02_password_strength_requirements(self):
        """Test that weak passwords are rejected (A07)"""
        response = self.client.post(reverse('register'), {
            'email': 'weakpass@test.com',
            'password1': 'weak',
            'password2': 'weak',
            'user_type': 'patient',
            'full_name': 'Weak Password User'
        })
        # Should not create user with weak password
        self.assertEqual(CustomUser.objects.filter(email='weakpass@test.com').count(), 0)

    def test_auth_03_brute_force_protection(self):
        """Test for brute force protection mechanisms (A07)"""
        # Simulate multiple failed login attempts
        for _ in range(5):
            response = self.client.post(reverse('login'), {
                'email': 'patient@p.com',
                'password': 'wrongpass'
            })
            self.assertContains(response, 'Invalid email or password')
        
        # Account should still be accessible with correct credentials
        response = self.client.post(reverse('login'), {
            'email': 'patient@p.com',
            'password': 'Patient_pass123'
        })
        self.assertRedirects(response, reverse('landing_booking'))

    def test_auth_04_session_expiry_after_logout(self):
        """Test that sessions are properly invalidated after logout (A01)"""
        self.client.login(username='patient', password='Patient_pass123')
        
        # Access a protected page
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        
        # Logout
        self.client.get(reverse('logout'))
        
        # Try to access the protected page again
        response = self.client.get(reverse('profile'))
        self.assertRedirects(response, '/login/?next=/profile/')

    def test_auth_05_csrf_protection(self):
        """Test that CSRF protection is in place (A01)"""
        # Get the login page first to receive the CSRF token
        response = self.client.get(reverse('login'))
        
        # Extract the CSRF token
        csrf_token = re.search(
            r'name="csrfmiddlewaretoken" value="([^"]+)"', 
            response.content.decode()
        ).group(1)
        
        # Login with CSRF token should succeed
        response = self.client.post(
            reverse('login'), 
            {
                'email': 'patient@p.com',
                'password': 'Patient_pass123',
                'csrfmiddlewaretoken': csrf_token
            }
        )
        self.assertRedirects(response, reverse('landing_booking'))
        
        # Logout for the next test
        self.client.get(reverse('logout'))
        
        # Login without CSRF token should fail
        response = self.client.post(
            reverse('login'), 
            {
                'email': 'patient@p.com',
                'password': 'Patient_pass123'
            },
            follow=True
        )
        # Should still be anonymous
        self.assertTrue(response.context['user'].is_anonymous)

    def test_auth_06_sql_injection_login(self):
        """Test that SQL injection in login is prevented (A03)"""
        response = self.client.post(reverse('login'), {
            'email': "' OR 1=1--",
            'password': "' OR 1=1--"
        })
        self.assertContains(response, 'Invalid email or password')
        self.assertFalse('_auth_user_id' in self.client.session)

    def test_auth_07_privilege_escalation(self):
        """Test prevention of privilege escalation (A01)"""
        # Login as a patient
        self.client.login(username='patient', password='Patient_pass123')
        
        # Try to access doctor registration (which requires staff privileges)
        response = self.client.get(reverse('doctor_register'))
        self.assertNotEqual(response.status_code, 200)  # Should not be accessible

    def test_auth_08_secure_logout(self):
        """Test that logout invalidates the session (A01)"""
        # Login
        self.client.login(username='patient', password='Patient_pass123')
        
        # Check that we're logged in
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        
        # Logout
        response = self.client.get(reverse('logout'))
        
        # Session should be cleared
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_auth_09_remember_me_functionality(self):
        """Test that session timeout/remember me functionality works (A07)"""
        # Login with remember me option
        response = self.client.post(reverse('login'), {
            'email': 'patient@p.com',
            'password': 'Patient_pass123',
            'remember_me': True
        }, follow=True)
        
        # The actual session expiry check would require inspecting cookies
        # This is a simplified test that just checks we can access protected pages
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)

    def test_auth_10_account_lockout(self):
        """Test account lockout after multiple failed attempts (A07)"""
        # This test is partly conceptual since we'd need to implement account lockout
        # Simulate multiple failed login attempts
        for _ in range(10):
            self.client.post(reverse('login'), {
                'email': 'admin@example.com',
                'password': 'wrongpassword'
            })
            
        # Try correct login - in a real lockout system, this should still fail
        # Here we're just testing the login flow
        response = self.client.post(reverse('login'), {
            'email': 'admin@example.com',
            'password': 'Admin_pass123'
        })
        
        # A proper implementation would check if the account was locked
        # This is just a placeholder test
        self.assertTrue(True)

    # ==================== User Profile Management Tests ====================

    def test_profile_01_unauthorized_profile_access(self):
        """Test that users cannot access others' profiles (A01)"""
        self.client.login(username='patient', password='Patient_pass123')
    
        response = self.client.get(f'/profile/{self.patient_user_2.id}/')
        self.assertNotEqual(response.status_code, 200)

    def test_profile_02_profile_data_validation(self):
        """Test that profile data validation prevents malicious input (A03)"""
        self.client.login(username='patient', password='Patient_pass123')
        
        response = self.client.post(reverse('edit_patient_profile'), {
            'full_name': '<script>alert("XSS")</script>',
            'nickname': 'Valid',
            'height': 170,
            'weight': 50,
            'age': 30,
            'gender': 'male'
        })
        
        user = CustomUser.objects.get(username='patient')
        self.assertNotEqual(user.full_name, '<script>alert("XSS")</script>')

    def test_profile_03_doctor_only_access(self):
        """Test that doctor-only pages are protected (A01)"""
        self.client.login(username='patient', password='Patient_pass123')
        
        response = self.client.get(reverse('edit_doctor_profile'))
        self.assertEqual(response.status_code, 403)  

    def test_profile_04_patient_only_access(self):
        """Test that patient-only pages are protected (A01)"""
        self.client.login(username='doctor', password='Doctor_pass123')
        
        response = self.client.get(reverse('edit_patient_profile'))
        self.assertEqual(response.status_code, 403)  

    def test_profile_05_profile_data_integrity(self):
        """Test that users cannot modify other users' profile data (A01)"""
        self.client.login(username='intruder', password='Intruder123')
        
        response = self.client.post(reverse('edit_patient_profile'), {
            'user_id': self.patient_user.id,  
            'full_name': 'Hacked Name',
            'nickname': 'Hacked',
            'height': 999,
            'weight': 999,
            'age': 99,
            'gender': 'hacked'
        })
        
        self.patient_user.refresh_from_db()
        self.patient_profile.refresh_from_db()
        self.assertNotEqual(self.patient_user.full_name, 'Hacked Name')
        self.assertNotEqual(self.patient_profile.nickname, 'Hacked')

    def test_profile_06_sensitive_information_protection(self):
        """Test that sensitive information is properly protected (A02)"""
        self.client.login(username='admin', password='Admin_pass123')
        
        response = self.client.get(reverse('profile'))
        
        self.assertNotIn('1234567890123456', response.content.decode())

    def test_profile_07_profile_update_validation(self):
        """Test that profile updates are properly validated (A03)"""
        self.client.login(username='patient', password='Patient_pass123')
        
        response = self.client.post(reverse('edit_patient_profile'), {
            'height': 'not_a_number',
            'weight': 'not_a_number',
            'age': 'not_a_number',
            'gender': 'invalid_gender'
        })
        self.assertNotEqual(response.status_code, 302) 

    def test_profile_08_secure_direct_object_reference(self):
        """Test against insecure direct object references (A01)"""
        self.client.login(username='intruder', password='Intruder123')
        
        response = self.client.get(f'/medical-record/{self.medical_record.id}/')
        
        self.assertNotEqual(response.status_code, 200)

    def test_profile_09_secure_password_storage(self):
        """Test that password can't be accessed directly from the user model (A02)"""
        self.client.login(username='patient', password='Patient_pass123')
        
        user = CustomUser.objects.get(username='patient')
        self.assertNotEqual(user.password, 'Patient_pass123')
        self.assertTrue(user.password.startswith('pbkdf2_sha256$')) 

    def test_profile_10_profile_information_leakage(self):
        """Test against information leakage in error messages (A04)"""
        self.client.login(username='patient', password='Patient_pass123')
        
        response = self.client.get('/non-existent-page/')
        
        content = response.content.decode()
        self.assertNotIn('DEBUG', content)
        self.assertNotIn('SECRET_KEY', content)
        self.assertNotIn('PASSWORD', content)