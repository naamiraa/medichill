from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator

class CustomUser(AbstractUser):
    USER_TYPE_CHOICES = (
        ('patient', 'Pasien'),
        ('doctor', 'Dokter')
    )
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES)
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$', 
        message="Format nomor telepon harus dalam format: '+62123456789'"
    )
    phone_number = models.CharField(validators=[phone_regex], max_length=17, blank=True)
    full_name = models.CharField(max_length=255, blank=True)  

class DoctorProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    speciality = models.CharField(max_length=100, blank=True)
    medical_practice_license = models.CharField(max_length=100, blank=True)
    practice_days = models.CharField(max_length=100, blank=True)
    practice_hours = models.CharField(max_length=100, blank=True)
    age = models.IntegerField(null=True, blank=True)

class PatientProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    height = models.FloatField(null=True, blank=True)
    weight = models.FloatField(null=True, blank=True)
    age = models.IntegerField(null=True, blank=True)
    GENDER_CHOICES = (
    ('male', 'Laki-laki'),
    ('female', 'Perempuan'),
    ('other', 'Lainnya')
    )
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)
    nickname = models.CharField(max_length=100, blank=True) 