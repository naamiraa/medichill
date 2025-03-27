from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator

class CustomUser(AbstractUser):
    USER_TYPE_CHOICES = (
        ('patient', 'Pasien'),
        ('doctor', 'Dokter')
    )
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='patient')

    phone_regex = RegexValidator(
        regex=r'^(\+62|62|0)8[1-9][0-9]{6,9}$',
        message="Nomor telepon harus dalam format: +628123456789 atau 08123456789."
    )
    phone_number = models.CharField(validators=[phone_regex], max_length=17, blank=True)

    name_regex = RegexValidator(
        regex=r"^[A-Za-z'. ]+$",
        message="Nama hanya boleh mengandung huruf, tanda petik ('), dan titik(.)."
    )
    full_name = models.CharField(max_length=255, blank=True, validators=[name_regex])
    gambar = models.URLField(max_length=500, blank=True, null=True, default="https://i.ibb.co.com/czzv9rR/image.jpg")
    
class DoctorProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)

    speciality_regex = RegexValidator(
        regex=r'^[A-Z][a-zA-Z ]+$',
        message="Spesialisasi harus dimulai dengan huruf kapital dan tidak boleh mengandung angka."
    )
    speciality = models.CharField(max_length=100, blank=True, validators=[speciality_regex])

    license_regex = RegexValidator(
        regex=r'^\d{16}$',
        message="Nomor izin praktik harus terdiri dari 16 digit angka."
    )
    medical_practice_license = models.CharField(max_length=16, blank=True, validators=[license_regex])

    PRACTICE_DAYS_CHOICES = [
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
        ('Sunday', 'Sunday')
    ]
    practice_days = models.JSONField(default=list)  

    start_time = models.TimeField(blank=True, null=True)
    end_time = models.TimeField(blank=True, null=True)

    def get_formatted_practice_days(self):
        """
        Returns practice days as a formatted string
        """
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        sorted_days = sorted(self.practice_days, key=lambda x: day_order.index(x))
        return ', '.join(sorted_days)

    def get_formatted_practice_hours(self):
        """
        Returns practice hours in HH:MM format
        """
        if self.start_time and self.end_time:
            return f"{self.start_time.strftime('%H:%M')} - {self.end_time.strftime('%H:%M')}"
        return ""
    
    age_regex = RegexValidator(
        regex=r'^\d{1,3}$',
        message="Usia hanya boleh berisi angka dengan maksimal 3 digit."
    )
    age = models.IntegerField(null=True, blank=True, validators=[age_regex])

class PatientProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)

    height_regex = RegexValidator(
        regex=r'^\d{1,3}(\.\d{1,2})?$',
        message="Tinggi badan hanya boleh angka dan titik dengan maksimal 3 digit sebelum titik."
    )
    height = models.FloatField(null=True, blank=True, validators=[height_regex])

    weight_regex = RegexValidator(
        regex=r'^\d{1,3}(\.\d{1,2})?$',
        message="Berat badan hanya boleh angka dan titik dengan maksimal 3 digit sebelum titik."
    )
    weight = models.FloatField(null=True, blank=True, validators=[weight_regex])

    age_regex = RegexValidator(
        regex=r'^\d{1,3}$',
        message="Usia hanya boleh berisi angka dengan maksimal 3 digit."
    )
    age = models.IntegerField(null=True, blank=True, validators=[age_regex])

    GENDER_CHOICES = (
        ('male', 'Laki-laki'),
        ('female', 'Perempuan'),
        ('other', 'Lainnya')
    )
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)

    nickname_regex = RegexValidator(
        regex=r'^[A-Z][a-zA-Z ]+$',
        message="Nama panggilan harus diawali huruf kapital dan tidak boleh mengandung angka."
    )
    nickname = models.CharField(max_length=100, blank=True, validators=[nickname_regex])
