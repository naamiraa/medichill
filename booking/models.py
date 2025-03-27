from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from userprofile.models import DoctorProfile, PatientProfile

# booking/models.py
from userprofile.models import DoctorProfile, PatientProfile

class Booking(models.Model):
    dokter = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE)
    pasien = models.ForeignKey(PatientProfile, on_delete=models.CASCADE)
    tanggal = models.DateField()
    jam = models.CharField(max_length=5)
    status = models.CharField(max_length=20, default='Menunggu')
    nomor_antrian = models.CharField(max_length=10, blank=True)
    
    def save(self, *args, **kwargs):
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