from django import forms
from .models import DoctorProfile, PatientProfile, CustomUser

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['full_name','phone_number', 'email']

class DoctorProfileForm(forms.ModelForm):
    class Meta:
        model = DoctorProfile
        fields = ['speciality', 'medical_practice_license', 'practice_days', 'practice_hours','age']

class PatientProfileForm(forms.ModelForm):
    class Meta:
        model = PatientProfile
        fields = ['nickname','gender','height', 'weight', 'age']