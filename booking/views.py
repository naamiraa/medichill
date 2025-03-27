from datetime import datetime, timedelta
from django.utils import timezone
from django.shortcuts import render
from .models import Doctor, PracticeSchedule
from django.db.models import Prefetch
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
import json
from .forms import (
    DoctorRegistrationForm, DoctorLoginForm,
    PatientRegistrationForm, PatientLoginForm
)
from .models import Doctor, Patient, Booking

def landing_booking(request):
    # Prefetch practice schedules to optimize queries
    doctors = Doctor.objects.prefetch_related(
        Prefetch('practice_schedules', 
                queryset=PracticeSchedule.objects.order_by('day')))
    
    context = {
        'doctors': doctors
    }
    return render(request, 'booking_page.html', context)

from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from datetime import datetime, timedelta
import json
import logging

logger = logging.getLogger(__name__)

@login_required(login_url='patient_login')
def info_booking(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    
    # Get available time slots
    available_slots = []
    today = timezone.now().date()
    
    for schedule in doctor.practice_schedules.all():
        current = schedule.start_time
        end = schedule.end_time
        
        while current < end:
            available_slots.append(current.strftime('%H:%M'))
            current = (datetime.combine(today, current) + timedelta(minutes=30)).time()

    # Get already booked slots
    booked_slots = Booking.objects.filter(
        dokter=doctor,
        tanggal__gte=today
    ).values_list('jam', flat=True)

    context = {
        'dokter': doctor,
        'nama_dokter': doctor.full_name,
        'spesialisasi': doctor.specialty,
        'foto_dokter': doctor.profile_picture.url if doctor.profile_picture else '',
        'available_time_slots': sorted(set(available_slots)),
        'booked_time_slots': list(booked_slots),
        'default_date': timezone.now().strftime('%Y-%m-%d')
    }
    return render(request, 'info_booking.html', context)

@csrf_exempt  # Temporary for testing, remove in production
@login_required(login_url='patient_login')
@csrf_exempt  # Temporary for testing, remove in production
@login_required(login_url='patient_login')
def create_booking(request, pk):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid method'}, status=405)

    try:
        # Get data from POST request (only date and time now)
        tanggal_str = request.POST.get('tanggal')
        jam_str = request.POST.get('jam')

        # Validate required fields
        print(f"Debug values - dokter_id: tanggal_str: {tanggal_str}, jam_str: {jam_str}")

        if not all([tanggal_str, jam_str]):
            return JsonResponse({
                'success': False,
                'message': 'All fields are required {tanggal, jam}'
            }, status=400)

        # Parse dates
        try:
            tanggal = datetime.strptime(tanggal_str, '%Y-%m-%d').date()
            jam = datetime.strptime(jam_str, '%H:%M').time()
        except ValueError:
            return JsonResponse({
                'success': False,
                'message': 'Invalid date/time format (expected YYYY-MM-DD for date and HH:MM for time)'
            }, status=400)

        # Get doctor and patient
        try:
            doctor = get_object_or_404(Doctor, pk=pk)
            pasien = Patient.objects.get(user=request.user)
        except Doctor.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Doctor not found'
            }, status=404)
        except AttributeError:
            return JsonResponse({
                'success': False,
                'message': 'Patient profile missing'
            }, status=403)

        # Check if slot is available
        if Booking.objects.filter(dokter=doctor, tanggal=tanggal, jam=jam_str).exists():
            return JsonResponse({
                'success': False,
                'message': 'Time slot already booked'
            }, status=400)

        # Create booking
        booking = Booking.objects.create(
            dokter=doctor,
            pasien=pasien,
            tanggal=tanggal,
            jam=jam_str,
            status='Menunggu'
        )

        return JsonResponse({
            'success': True,
            'booking_id': booking.id,
            'nomor_antrian': booking.nomor_antrian,
            'jam_display': f"{jam.strftime('%H:%M')}-{(datetime.combine(tanggal, jam) + timedelta(minutes=30)).time().strftime('%H:%M')}",
            'dokter_name': f"{doctor.user.first_name} {doctor.user.last_name}"
        })

    except Exception as e:
        logger.error(f"Booking error: {str(e)}", exc_info=True)
        return JsonResponse({
            'success': False,
            'message': 'Server error'
        }, status=500)
    
# Doctor Auth Views
def doctor_register(request):
    if request.method == 'POST':
        form = DoctorRegistrationForm(request.POST)
        if form.is_valid():
            # Simpan user terlebih dahulu
            user = form.save(commit=False)
            user.is_doctor = True
            user.save()
            
            # Buat doctor profile
            doctor = Doctor.objects.create(
                user=user,
                email=form.cleaned_data['email'],
                full_name=form.cleaned_data['full_name'],
                medical_license=form.cleaned_data['medical_license'],
                specialty=form.cleaned_data['specialty'],
                age=form.cleaned_data['age']
            )
            
            # Buat jadwal praktek untuk setiap hari yang dipilih
            for day in form.cleaned_data['practice_days']:
                PracticeSchedule.objects.create(
                    doctor=doctor,
                    day=day,
                    start_time=form.cleaned_data['default_start_time'],
                    end_time=form.cleaned_data['default_end_time']
                )
            
            messages.success(request, 'Doctor registration successful! Please login.')
            return redirect('doctor_login')
    else:
        form = DoctorRegistrationForm()
    
    return render(request, 'auth/doctor_register.html', {'form': form})


def doctor_login(request):
    if request.method == 'POST':
        form = DoctorLoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('doctor_dashboard')
    else:
        form = DoctorLoginForm()
    return render(request, 'auth/doctor_login.html', {'form': form})

# Patient Auth Views
def patient_register(request):
    if request.method == 'POST':
        form = PatientRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_patient = True
            user.save()
            
            Patient.objects.create(
                user=user,
                email=form.cleaned_data['email'],
                full_name=form.cleaned_data['full_name'],
                gender=form.cleaned_data['gender'],
                age=form.cleaned_data['age'],
                phone_number=form.cleaned_data['phone_number'],
                medical_info=form.cleaned_data['medical_info'],
                height=form.cleaned_data['height'],
                weight=form.cleaned_data['weight'],
                nick_name=form.cleaned_data['nick_name']
            )
            
            messages.success(request, 'Patient registration successful! Please login.')
            return redirect('patient_login')
    else:
        form = PatientRegistrationForm()
    
    return render(request, 'auth/patient_register.html', {
        'form': form,
        'title': 'Patient Registration'
    })

def patient_login(request):
    if request.method == 'POST':
        form = PatientLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None and user.is_patient:
                login(request, user)
                # Redirect ke landing_booking setelah login sukses
                return redirect('landing_booking')
    else:
        form = PatientLoginForm()
    
    return render(request, 'auth/patient_login.html', {'form': form})

# Common Views
@login_required
def custom_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')

# Dashboard Views
@login_required
def doctor_dashboard(request):
    if not request.user.is_doctor:
        return redirect('home')
    return render(request, 'doctor/dashboard.html')

@login_required
def patient_dashboard(request):
    if not request.user.is_patient:
        return redirect('home')
    return render(request, 'patient/dashboard.html')
# Create your views here.
