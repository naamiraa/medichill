from django.urls import path
from .views import edit_doctor_profile, edit_patient_profile, profile_view

urlpatterns = [
    path('', profile_view, name='profile'),
    path('edit/patient/', edit_patient_profile, name='edit_patient_profile'),
    path('edit/doctor/', edit_doctor_profile, name='edit_doctor_profile'),
]