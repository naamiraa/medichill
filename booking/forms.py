from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import get_user_model
from .models import Doctor, Patient

User = get_user_model()

# booking/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Doctor, PracticeSchedule

class DoctorRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    full_name = forms.CharField(max_length=100)
    medical_license = forms.CharField(max_length=50)
    specialty = forms.CharField(max_length=100)
    age = forms.IntegerField()
    
    # Default practice hours
    default_start_time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time'}),
        initial='08:00'
    )
    default_end_time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time'}),
        initial='17:00'
    )
    
    practice_days = forms.MultipleChoiceField(
        choices=PracticeSchedule.DAY_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=True
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_doctor = True
        if commit:
            user.save()
            doctor = Doctor.objects.create(
                user=user,
                email=self.cleaned_data['email'],
                full_name=self.cleaned_data['full_name'],
                medical_license=self.cleaned_data['medical_license'],
                specialty=self.cleaned_data['specialty'],
                age=self.cleaned_data['age']
            )
            
            # Create practice schedules
            for day in self.cleaned_data['practice_days']:
                PracticeSchedule.objects.create(
                    doctor=doctor,
                    day=day,
                    start_time=self.cleaned_data['default_start_time'],
                    end_time=self.cleaned_data['default_end_time']
                )
        return user

class DoctorLoginForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        if not user.is_doctor:
            raise forms.ValidationError(
                "Only doctor accounts can login here.",
                code='doctor_login_only'
            )

class PatientRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'Email address'
    }))
    full_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Full Name'
    }))
    gender = forms.ChoiceField(choices=[
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other')
    ], widget=forms.Select(attrs={'class': 'form-select'}))
    age = forms.IntegerField(widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': 'Age'
    }))
    phone_number = forms.CharField(max_length=20, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Phone Number'
    }))
    medical_info = forms.CharField(required=False, widget=forms.Textarea(attrs={
        'class': 'form-control',
        'placeholder': 'Medical Information',
        'rows': 3
    }))
    height = forms.CharField(required=False, max_length=10, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Height (cm)'
    }))
    weight = forms.CharField(required=False, max_length=10, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Weight (kg)'
    }))
    nick_name = forms.CharField(required=False, max_length=50, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Nickname'
    }))

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm Password'})

class PatientLoginForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        if not user.is_patient:
            raise forms.ValidationError(
                "Only patient accounts can login here.",
                code='patient_login_only'
            )