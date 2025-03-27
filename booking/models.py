from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class User(AbstractUser):
    is_doctor = models.BooleanField(default=False)
    is_patient = models.BooleanField(default=False)
    
    # Untuk menghindari clash dengan permission
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='booking_user_set',
        blank=True,
        verbose_name='groups'
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='booking_user_set',
        blank=True,
        verbose_name='user permissions'
    )

class Doctor(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='doctor_profile',
        primary_key=True
    )
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=100)
    medical_license = models.CharField(max_length=50)
    specialty = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    profile_picture = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        help_text="URL gambar profil dokter dari internet"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class PracticeSchedule(models.Model):
    DAY_CHOICES = [
        ('Senin', 'Senin'),
        ('Selasa', 'Selasa'),
        ('Rabu', 'Rabu'),
        ('Kamis', 'Kamis'),
        ('Jumat', 'Jumat'),
        ('Sabtu', 'Sabtu'),
        ('Minggu', 'Minggu'),
    ]
    
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='practice_schedules')
    day = models.CharField(max_length=10, choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    
    class Meta:
        unique_together = ('doctor', 'day')
        ordering = ['day']
    
    def __str__(self):
        return f"{self.get_day_display()}: {self.start_time.strftime('%H.%M')}-{self.end_time.strftime('%H.%M')}"

class Patient(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='patient_profile'
    )
    email = models.EmailField(unique=True)
    
    # Profile Information
    full_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=[
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other')
    ])
    medical_info = models.TextField(blank=True)
    height = models.CharField(max_length=10, blank=True)
    nick_name = models.CharField(max_length=50, blank=True)
    age = models.PositiveIntegerField()
    weight = models.CharField(max_length=10, blank=True)
    phone_number = models.CharField(max_length=20)
    
    # Additional Fields
    profile_picture = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        help_text="URL gambar profil dokter dari internet"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    

class Booking(models.Model):
    dokter = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    
    pasien = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    
    HARI_CHOICES = [
        ('Senin', 'Senin'),
        ('Selasa', 'Selasa'),
        ('Rabu', 'Rabu'),
        ('Kamis', 'Kamis'),
        ('Jumat', 'Jumat'),
        ('Sabtu', 'Sabtu'),
        ('Minggu', 'Minggu'),
    ]
    
    tanggal = models.DateField()
    hari = models.CharField(
        max_length=10,
        choices=HARI_CHOICES,
        editable=False
    )
    
    nomor_antrian = models.CharField(
        max_length=9,
        unique=True,
        blank=True,
        editable=False,
        verbose_name='Nomor Antrian'
    )
    
    JAM_CHOICES = [
        ('08:00', '08:00'),
        ('09:00', '09:00'),
        ('10:00', '10:00'),
        ('11:00', '11:00'),
        ('13:00', '13:00'),
        ('14:00', '14:00'),
        ('15:00', '15:00'),
        ('16:00', '16:00'),
    ]
    jam = models.CharField(max_length=5, choices=JAM_CHOICES)
    
    STATUS_CHOICES = [
        ('Menunggu', 'Menunggu Konfirmasi'),
        ('Dikonfirmasi', 'Dikonfirmasi'),
        ('Selesai', 'Selesai'),
        ('Dibatalkan', 'Dibatalkan'),
    ]
    status = models.CharField(
        max_length=12,
        choices=STATUS_CHOICES,
        default='Menunggu'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['tanggal', 'jam']
        unique_together = ['dokter', 'tanggal', 'jam']
    
    def save(self, *args, **kwargs):
        # Auto-set hari based on tanggal
        day_map = {
            0: 'Senin',
            1: 'Selasa',
            2: 'Rabu',
            3: 'Kamis',
            4: 'Jumat',
            5: 'Sabtu',
            6: 'Minggu'
        }
        self.hari = day_map[self.tanggal.weekday()]
        
        # Generate nomor_antrian jika booking baru
        if not self.pk and not self.nomor_antrian:
            date_part = self.tanggal.strftime('%y%m%d')
            
            # Cari nomor urut terakhir untuk tanggal ini
            last_booking = Booking.objects.filter(
                nomor_antrian__startswith=date_part
            ).order_by('-nomor_antrian').first()
            
            if last_booking:
                last_seq = int(last_booking.nomor_antrian[6:])
                new_seq = last_seq + 1
            else:
                new_seq = 1
            
            self.nomor_antrian = f"{date_part}{new_seq:03d}"
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Booking #{self.nomor_antrian}: {self.pasien} -> {self.dokter} ({self.tanggal} {self.jam})"