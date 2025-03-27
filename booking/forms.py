# from django import forms
# from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
# from django.contrib.auth import get_user_model


# User = get_user_model()

# class DoctorRegistrationForm(UserCreationForm):
#     email = forms.EmailField(required=True)
#     full_name = forms.CharField(max_length=100)
#     medical_license = forms.CharField(max_length=50)
#     specialty = forms.CharField(max_length=100)
#     age = forms.IntegerField()

#     # Default practice hours
#     start_time = forms.TimeField(
#         widget=forms.TimeInput(attrs={'type': 'time'}),
#         initial='08:00'
#     )
#     end_time = forms.TimeField(
#         widget=forms.TimeInput(attrs={'type': 'time'}),
#         initial='17:00'
#     )

#     class Meta:
#         model = User
#         fields = ['username', 'email', 'password1', 'password2']
    
#     def save(self, commit=True):
#         user = super().save(commit=False)
#         user.is_doctor = True
#         if commit:
#             user.save()
#             Doctor.objects.create(
#                 user=user,
#                 email=self.cleaned_data['email'],
#                 full_name=self.cleaned_data['full_name'],
#                 medical_license=self.cleaned_data['medical_license'],
#                 specialty=self.cleaned_data['specialty'],
#                 age=self.cleaned_data['age'],
#                 start_time=self.cleaned_data['start_time'],
#                 end_time=self.cleaned_data['end_time']
#             )
#         return user

# class DoctorLoginForm(AuthenticationForm):
#     def confirm_login_allowed(self, user):
#         if not user.is_doctor:
#             raise forms.ValidationError(
#                 "Only doctor accounts can login here.",
#                 code='doctor_login_only'
#             )

# class PatientRegistrationForm(UserCreationForm):
#     email = forms.EmailField(required=True)
#     full_name = forms.CharField(max_length=100)
#     gender = forms.ChoiceField(choices=[
#         ('Male', 'Male'),
#         ('Female', 'Female'),
#         ('Other', 'Other')
#     ])
#     age = forms.IntegerField()
#     phone_number = forms.CharField(max_length=20)
#     medical_info = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 3}))
#     height = forms.CharField(required=False, max_length=10)
#     weight = forms.CharField(required=False, max_length=10)
#     nick_name = forms.CharField(required=False, max_length=50)

#     class Meta:
#         model = User
#         fields = ['username', 'email', 'password1', 'password2']
    
#     def save(self, commit=True):
#         user = super().save(commit=False)
#         user.is_patient = True
#         if commit:
#             user.save()
#             Patient.objects.create(
#                 user=user,
#                 email=self.cleaned_data['email'],
#                 full_name=self.cleaned_data['full_name'],
#                 gender=self.cleaned_data['gender'],
#                 age=self.cleaned_data['age'],
#                 phone_number=self.cleaned_data['phone_number'],
#                 medical_info=self.cleaned_data['medical_info'],
#                 height=self.cleaned_data['height'],
#                 weight=self.cleaned_data['weight'],
#                 nick_name=self.cleaned_data['nick_name']
#             )
#         return user

# class PatientLoginForm(AuthenticationForm):
#     def confirm_login_allowed(self, user):
#         if not user.is_patient:
#             raise forms.ValidationError(
#                 "Only patient accounts can login here.",
#                 code='patient_login_only'
#             )
