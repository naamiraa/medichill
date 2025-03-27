from django import forms
from .models import DoctorProfile, PatientProfile, CustomUser

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['full_name', 'phone_number', 'email', 'gambar']
        error_messages = {
            'full_name': {
                'invalid': "Nama hanya boleh mengandung huruf, tanda petik (' '), dan titik (.).",
            },
            'phone_number': {
                'invalid': "Gunakan format yang benar: +628123456789 atau 08123456789.",
            }
        }

class DoctorProfileForm(forms.ModelForm):
    practice_days = forms.MultipleChoiceField(
        choices=DoctorProfile.PRACTICE_DAYS_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    start_time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time'}),
        required=False
    )
    end_time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time'}),
        required=False
    )
    class Meta:
        model = DoctorProfile
        fields = ['speciality', 'medical_practice_license', 'practice_days', 'start_time', 'end_time', 'age']
        error_messages = {
            'speciality': {
                'invalid': "Harus diawali huruf kapital dan tidak boleh mengandung angka.",
            },
            'medical_practice_license': {
                'invalid': "Harus 16 digit angka.",
            },
            'practice_days': {
                'invalid': "Hanya boleh berisi angka.",
            },
            # 'practice_hours': {
            #     'invalid': "Hanya boleh berisi angka.",
            # },
            'age': {
                'invalid': "Usia maksimal 3 digit.",
            }
        }

class PatientProfileForm(forms.ModelForm):
    class Meta:
        model = PatientProfile
        fields = ['nickname', 'gender', 'height', 'weight', 'age']
        error_messages = {
            'nickname': {
                'invalid': "Harus diawali huruf kapital dan tidak boleh mengandung angka.",
            },
            'height': {
                'invalid': "Gunakan format yang benar, maksimal 3 digit sebelum koma.",
            },
            'weight': {
                'invalid': "Gunakan format yang benar, maksimal 3 digit sebelum koma.",
            },
            'age': {
                'invalid': "Usia maksimal 3 digit.",
            }
        }
