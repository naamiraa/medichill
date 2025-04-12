from django.db import models
from userprofile.models import CustomUser, DoctorProfile, PatientProfile
from booking.models import Booking
from django.utils import timezone

class ChatMessage(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE)
    sender = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    message = models.TextField()
    timestamp = models.DateTimeField(default=timezone.now)

    def is_doctor(self):
        return self.sender.user_type == 'doctor'
