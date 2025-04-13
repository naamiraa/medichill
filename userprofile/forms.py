from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.validators import RegexValidator
from .models import DoctorProfile, PatientProfile, CustomUser


class UserRegistrationForm(UserCreationForm):
    USER_TYPE_CHOICES = (
        ('patient', 'Pasien'),
        ('doctor', 'Dokter')
    )
    
    phone_regex = RegexValidator(
        regex=r'^(\+62|62|0)8[1-9][0-9]{6,9}$',
        message="Nomor telepon harus dalam format: +628123456789 atau 08123456789."
    )
    
    phone_number = forms.CharField(
        validators=[phone_regex],
        widget=forms.TextInput(attrs={'class': 'w-full p-3 border rounded-lg mt-1', 'placeholder': 'Enter your phone number'}),
        required=False
    )
    
    user_type = forms.ChoiceField(
        choices=USER_TYPE_CHOICES, 
        widget=forms.Select(attrs={'class': 'w-full p-3 border rounded-lg mt-1'}),
        required=True
    )
    
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'w-full p-3 border rounded-lg mt-1', 'placeholder': 'Enter your email address'}),
        required=True
    )
    
    full_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'w-full p-3 border rounded-lg mt-1', 'placeholder': 'Enter your full name'}),
        required=True
    )
    
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'w-full p-3 border rounded-lg mt-1', 'placeholder': 'Create a password'}),
        help_text="Use 8 or more characters with a mix of letters, numbers & symbols"
    )
    
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'class': 'w-full p-3 border rounded-lg mt-1', 'placeholder': 'Confirm your password'})
    )

    class Meta:
        model = CustomUser
        fields = ['full_name', 'email', 'phone_number', 'password1', 'password2']

class UserLoginForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'w-full p-3 border rounded-lg mt-1', 'placeholder': 'Enter your email address'}),
        required=True
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'w-full p-3 border rounded-lg mt-1', 'placeholder': 'Enter your password'}),
        required=True
    )
    remember_me = forms.BooleanField(required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].required = True
        self.fields['password'].required = True
        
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

class DoctorRegistrationForm(UserCreationForm):
    speciality = forms.CharField(
        max_length=100, 
        required=True,
        validators=[RegexValidator(
            regex=r'^[A-Z][a-zA-Z ]+$', 
            message="Spesialisasi harus dimulai dengan huruf kapital dan tidak boleh mengandung angka."
        )]
    )
    medical_practice_license = forms.CharField(
        max_length=16, 
        required=True,
        validators=[RegexValidator(
            regex=r'^\d{16}$', 
            message="Nomor izin praktik harus terdiri dari 16 digit angka."
        )]
    )
    practice_days = forms.MultipleChoiceField(
        choices=DoctorProfile.PRACTICE_DAYS_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=True
    )
    start_time = forms.TimeField(required=True, widget=forms.TimeInput(attrs={'type': 'time'}))
    end_time = forms.TimeField(required=True, widget=forms.TimeInput(attrs={'type': 'time'}))
    age = forms.IntegerField(
        required=True,
        validators=[RegexValidator(
            regex=r'^\d{1,3}$', 
            message="Usia hanya boleh berisi angka dengan maksimal 3 digit."
        )]
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'password1', 'password2', 'phone_number', 'full_name', 'gambar',
                  'speciality', 'medical_practice_license', 'practice_days', 'start_time', 'end_time', 'age')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = 'doctor'
        
        if commit:
            user.save()
            
            # Buat DoctorProfile
            DoctorProfile.objects.create(
                user=user,
                speciality=self.cleaned_data['speciality'],
                medical_practice_license=self.cleaned_data['medical_practice_license'],
                practice_days=self.cleaned_data['practice_days'],  # Ini akan otomatis dikonversi ke JSON
                start_time=self.cleaned_data['start_time'],
                end_time=self.cleaned_data['end_time'],
                age=self.cleaned_data['age']
            )
        
        return user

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
