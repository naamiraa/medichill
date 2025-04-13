from datetime import datetime, time
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .forms import DoctorProfileForm, UserRegistrationForm, UserLoginForm
from userprofile.models import CustomUser, DoctorProfile, PatientProfile
from .forms import UserUpdateForm, DoctorRegistrationForm, PatientProfileForm


def is_staff_user(user):
    return user.is_staff

@user_passes_test(is_staff_user)
def doctor_register(request):
    if request.method == 'POST':
        form = DoctorRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.user_type = 'doctor'
            user.save()

            DoctorProfile.objects.create(
                user=user,
                speciality=form.cleaned_data.get('speciality'),
                medical_practice_license=form.cleaned_data.get('medical_practice_license'),
                practice_days=form.cleaned_data.get('practice_days'),
                start_time=form.cleaned_data.get('start_time'),
                end_time=form.cleaned_data.get('end_time'),
                age=form.cleaned_data.get('age')
            )

            login(request, user)
            messages.success(request, 'Doctor registration successful!')
            return redirect('booking') 
    else:
        form = DoctorRegistrationForm()

    return render(request, 'doctor_register.html', {'form': form, 'user_type': 'doctor'})

def register_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.username = form.cleaned_data['email']
            user.user_type =  form.cleaned_data['user_type']
            user.save()
            
            if user.user_type == 'patient':
                PatientProfile.objects.create(user=user)
            elif user.user_type == 'doctor':
                DoctorProfile.objects.create(user=user)
          
            authenticated_user = authenticate(
                request, 
                username=user.username, 
                password=form.cleaned_data['password1']
            )
            if authenticated_user:
                login(request, authenticated_user)
                return redirect('profile') 
    else:
        form = UserRegistrationForm()
    
    return render(request, 'register.html', {'form': form})


# def login_view(request):
#     if request.user.is_authenticated:
#         if request.user.user_type == 'patient':
#             return redirect('landing_booking')
#         elif request.user.user_type == 'doctor':
#             return redirect('dashboard_dokter')
        
#     if 'failed_login_attempts' not in request.session:
#         request.session['failed_login_attempts'] = 0

#     if request.method == 'POST':
#         form = UserLoginForm(request.POST)
#         if form.is_valid():
#             email = form.cleaned_data['email']
#             password = form.cleaned_data['password']
           
#             if "'" in email or "--" in email:
#                 messages.error(request, 'Invalid email or password')
#                 return render(request, 'login.html', {'form': form})
            
#             user = authenticate(request, username=email, password=password)
            
#             if user is not None:
#                 if request.POST.get('remember_me'):
#                     request.session.set_expiry(30 * 24 * 60 * 60)
#                 else:
#                     request.session.set_expiry(0)
#                 login(request, user)

#                 if user.user_type == 'patient':
#                     return redirect('landing_booking')
#                 elif user.user_type == 'doctor':
#                     return redirect('dashboard_dokter')
                
#             else:
#                 messages.error(request, 'Invalid email or password')
#                 request.session['failed_login_attempts'] += 1
                
#                 if request.session['failed_login_attempts'] >= 5:
#                     form.add_error(None, 'Multiple failed login attempts detected. Please ensure you are using correct credentials.')
#                 else:
#                     form.add_error(None, 'Invalid email or password')
#     else:
#         form = UserLoginForm()
    
#     return render(request, 'login.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        if request.user.user_type == 'patient':
            return redirect('landing_booking')
        elif request.user.user_type == 'doctor':
            return redirect('dashboard_dokter')
    
    if 'failed_login_attempts' not in request.session or isinstance(request.session['failed_login_attempts'], int):
        request.session['failed_login_attempts'] = {}
    
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            
            if "'" in email or "--" in email or ";" in email:
                messages.error(request, 'Invalid email format')
                return render(request, 'login.html', {'form': form})
            
            attempts_dict = request.session['failed_login_attempts']
            email_key = email.lower()  
            
            if email_key not in attempts_dict:
                attempts_dict[email_key] = {
                    'count': 0,
                    'last_attempt': None
                }
            
            email_attempts = attempts_dict[email_key]
            
            if email_attempts['count'] >= 5 and email_attempts['last_attempt']:
                from datetime import datetime, timedelta
                
                last_attempt = datetime.fromisoformat(email_attempts['last_attempt'])
                cooldown_time = timedelta(minutes=15)
                current_time = datetime.now()
                time_passed = current_time - last_attempt
                
                if time_passed < cooldown_time:
                    remaining_seconds = (cooldown_time - time_passed).seconds
                    remaining_minutes = remaining_seconds // 60 + 1
                    messages.error(request, f'Too many failed login attempts. Please try again in {remaining_minutes} minutes.')
                    return render(request, 'login.html', {'form': form, 'blocked': True})
                else:
                    email_attempts['count'] = 0
            
            user = authenticate(request, username=email, password=password)
            
            if user is not None:
                if email_key in attempts_dict:
                    attempts_dict[email_key]['count'] = 0
                request.session['failed_login_attempts'] = attempts_dict
                request.session.modified = True
                
                if request.POST.get('remember_me'):
                    request.session.set_expiry(30 * 24 * 60 * 60) 
                else:
                    request.session.set_expiry(0) 
                
                login(request, user)
                
                from django.utils import timezone
                user.last_login = timezone.now()
                user.save()
                
                if user.user_type == 'patient':
                    return redirect('landing_booking')
                elif user.user_type == 'doctor':
                    return redirect('dashboard_dokter')
            else:
                from datetime import datetime
                
                email_attempts['count'] += 1
                email_attempts['last_attempt'] = datetime.now().isoformat()
                attempts_dict[email_key] = email_attempts
                request.session['failed_login_attempts'] = attempts_dict
                request.session.modified = True 

                import time
                time.sleep(0.5)
                
                if email_attempts['count'] >= 5:
                    messages.error(request, 'Too many failed login attempts. This account is now locked for 15 minutes.')
                    return render(request, 'login.html', {'form': form, 'blocked': True})
                elif email_attempts['count'] >= 3:
                    attempts_left = 5 - email_attempts['count']
                    form.add_error(None, f'Invalid email or password. {attempts_left} attempts remaining before temporary lockout.')
                else:
                    form.add_error(None, 'Invalid email or password')
                messages.error(request, 'Invalid email or password')
    else:
        form = UserLoginForm()
    
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

def landing_page(request):
    if request.user.is_authenticated:
        if request.user.user_type == 'patient':
            return redirect('landing_booking')
        elif request.user.user_type == 'doctor':
            return redirect('dashboard_dokter')
    return render(request, 'landing_page.html')


@login_required
def profile_view(request):
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)

        if request.user.user_type == 'doctor':
            profile_form = DoctorProfileForm(request.POST, instance=getattr(request.user, 'doctorprofile', None))
        else:
            profile_form = PatientProfileForm(request.POST, instance=getattr(request.user, 'patientprofile', None))

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('profile')
    else:
        user_form = UserUpdateForm(instance=request.user)

        if request.user.user_type == 'doctor':
            profile_form = DoctorProfileForm(instance=getattr(request.user, 'doctorprofile', None))
            profile_data = getattr(request.user, 'doctorprofile', None)
            template = 'doctor_profile.html'
        else:
            profile_form = PatientProfileForm(instance=getattr(request.user, 'patientprofile', None))
            profile_data = getattr(request.user, 'patientprofile', None)
            template = 'patient_profile.html'

    return render(request, template, {
        'user_form': user_form,
        'profile_form': profile_form,
        'user': request.user,  
        'profile': profile_data  
    })

@login_required
def edit_patient_profile(request):
    if request.user.user_type != 'patient':
        return HttpResponseForbidden("Only Patients can access this page.")
    patient_profile, created = PatientProfile.objects.get_or_create(user=request.user) 
    
    if patient_profile.user != request.user:
        return HttpResponseForbidden("You are not allowed to edit this profile.")
    
    if request.method == 'POST':
        if 'user_id' in request.POST and int(request.POST['user_id']) != request.user.id:
            return HttpResponseForbidden("Attempted to modify another user's profile.")
        
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = PatientProfileForm(request.POST, instance=patient_profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('profile') 
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = PatientProfileForm(instance=patient_profile)

    return render(request, 'edit_patient.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'user': request.user,
        'profile': patient_profile,
    })
   
    
@login_required
def edit_doctor_profile(request):
    if request.user.user_type != 'doctor':
        return HttpResponseForbidden("Only doctors can access this page.")
    
    doctor_profile, created = DoctorProfile.objects.get_or_create(user=request.user)

    if doctor_profile.user != request.user:
        return HttpResponseForbidden("You are not allowed to edit this profile.")
    if request.method == 'POST':
        if 'user_id' in request.POST and int(request.POST['user_id']) != request.user.id:
            return HttpResponseForbidden("Attempted to modify another user's profile.")
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = DoctorProfileForm(request.POST, instance=doctor_profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('profile') 
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = DoctorProfileForm(instance=doctor_profile)

    return render(request, 'edit_doctor.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'user': request.user,
        'profile': doctor_profile,
    })

# @login_required
# def edit_doctor_profile(request):
#     """View untuk mengedit profil dokter"""
#     if request.method == 'POST':
#         user_form = UserUpdateForm(request.POST, instance=request.user)
#         profile_form = DoctorProfileForm(request.POST, instance=getattr(request.user, 'doctorprofile', None))

#         if user_form.is_valid() and profile_form.is_valid():
#             user_form.save()
#             profile_form.save()
#             return redirect('profile')

#     else:
#         user_form = UserUpdateForm(instance=request.user)
#         profile_form = DoctorProfileForm(instance=getattr(request.user, 'doctorprofile', None))

#     return render(request, 'edit_doctor.html', {
#         'user_form': user_form,
#         'profile_form': profile_form
#     })

# @login_required
# def profile_view(request):
#     if request.method == 'POST':
#         user_form = UserUpdateForm(request.POST, instance=request.user)
        
#         if request.user.user_type == 'doctor':
#             profile_form = DoctorProfileForm(request.POST, instance=request.user.doctorprofile)
#         else:
#             profile_form = PatientProfileForm(request.POST, instance=request.user.patientprofile)
        
#         if user_form.is_valid() and profile_form.is_valid():
#             user_form.save()
#             profile_form.save()
#             return redirect('profile')
#     else:
#         user_form = UserUpdateForm(instance=request.user)
        
#         if request.user.user_type == 'doctor':
#             profile_form = DoctorProfileForm(instance=request.user.doctorprofile)
#             template = 'profiles/doctor_profile.html'
#         else:
#             profile_form = PatientProfileForm(instance=request.user.patientprofile)
#             template = 'profiles/patient_profile.html'
    
#     return render(request, template, {
#         'user_form': user_form,
#         'profile_form': profile_form
#     })
