from django.db import models
from booking.models import Booking 

class MedicalRecord(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE) 
    disease = models.CharField(max_length=255)
    summary = models.TextField()
    treatment = models.TextField()

    def __str__(self):
        return f"Medical Record for {self.booking.pasien.user.username}"