from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from userprofile.models import DoctorProfile, PatientProfile
from .forms import UserUpdateForm, DoctorProfileForm, PatientProfileForm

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
    """View untuk mengedit profil pasien"""
    patient_profile, created = PatientProfile.objects.get_or_create(user=request.user)  # Pastikan profil pasien ada

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = PatientProfileForm(request.POST, instance=patient_profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('profile')  # Redirect ke halaman profile setelah edit sukses
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = PatientProfileForm(instance=patient_profile)

    return render(request, 'edit_patient.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'user': request.user,
        'profile': patient_profile,
    })
    # if request.method == 'POST':
    #     user_form = UserUpdateForm(request.POST, instance=request.user)
    #     profile_form = PatientProfileForm(request.POST, instance=getattr(request.user, 'patientprofile', None))

    #     if user_form.is_valid() and profile_form.is_valid():
    #         user_form.save()
    #         profile_form.save()
    #         return redirect('profile')

    # else:
    #     user_form = UserUpdateForm(instance=request.user)
    #     profile_form = PatientProfileForm(instance=getattr(request.user, 'patientprofile', None))

    # return render(request, 'edit_patient.html', {
    #     'user_form': user_form,
    #     'profile_form': profile_form
    # })
    # patient_profile, created = PatientProfile.objects.get_or_create(user=request.user)  # Pastikan profil pasien ada

    # if request.method == 'POST':
    #     form = PatientProfileForm(request.POST, instance=patient_profile)
    #     if form.is_valid():
    #         form.save()
    #         return redirect('profile')  # Redirect ke halaman profile setelah edit sukses
    # else:
    #     form = PatientProfileForm(instance=patient_profile)

    # return render(request, 'edit_patient.html', {'form': form, 'user': request.user, 'profile': patient_profile})
    
@login_required
def edit_doctor_profile(request):
    """View untuk mengedit profil dokter"""
    doctor_profile, created = DoctorProfile.objects.get_or_create(user=request.user)  # Pastikan profil dokter ada

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = DoctorProfileForm(request.POST, instance=doctor_profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('profile')  # Redirect ke halaman profil dokter setelah edit sukses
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