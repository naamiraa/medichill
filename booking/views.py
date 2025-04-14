from datetime import datetime, timedelta
from django.utils import timezone
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
import logging
from userprofile.models import DoctorProfile, PatientProfile
from .models import Booking
from django.views.decorators.csrf import csrf_protect


logger = logging.getLogger(__name__)

# Booking Views
def landing_booking(request):
    doctors = DoctorProfile.objects.all()
    return render(request, 'booking_page.html', {'doctors': doctors})

@login_required
def info_booking(request, pk):
    doctor = get_object_or_404(DoctorProfile, pk=pk)
    today = timezone.now().date()
    
    # Add date range for the calendar (e.g., today to 30 days in future)
    min_date = today
    max_date = today + timedelta(days=30)
    
    # Get available slots for default date (today)
    available_slots = []
    booked_slots = []
    
    if doctor.start_time and doctor.end_time:
        current = doctor.start_time
        while current < doctor.end_time:
            available_slots.append(current.strftime('%H:%M'))
            current = (datetime.combine(today, current) + timedelta(minutes=30)).time()
    
    booked_slots = Booking.objects.filter(dokter=doctor, tanggal=today).values_list('jam', flat=True)
    
    context = {
        'gambar': doctor.user.gambar,
        'dokter': doctor,
        'nama_dokter': doctor.user.full_name,
        'spesialisasi': doctor.speciality,
        'medical_practice_license': doctor.medical_practice_license,
        'available_time_slots': sorted(set(available_slots)),
        'booked_time_slots': list(booked_slots),
        'default_date': today.strftime('%Y-%m-%d'),
        'min_date': min_date.strftime('%Y-%m-%d'),
        'max_date': max_date.strftime('%Y-%m-%d')
    }
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        # For AJAX requests, return just the time slots partial
        selected_date_str = request.GET.get('date')
        selected_date = datetime.strptime(selected_date_str, '%Y-%m-%d').date()
        
        # Regenerate available slots for selected date
        available_slots = []
        if doctor.start_time and doctor.end_time:
            current = doctor.start_time
            while current < doctor.end_time:
                available_slots.append(current.strftime('%H:%M'))
                current = (datetime.combine(selected_date, current) + timedelta(minutes=30)).time()
        
        booked_slots = Booking.objects.filter(dokter=doctor, tanggal=selected_date).values_list('jam', flat=True)
        
        return render(request, 'partials/time_slots.html', {
            'available_time_slots': sorted(set(available_slots)),
            'booked_time_slots': list(booked_slots)
        })
    
    return render(request, 'info_booking.html', context)

@csrf_protect
@login_required
def create_booking(request, pk):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request method'}, status=405)
    
    try:
        # Input validation
        date_str = request.POST.get('tanggal')
        time_str = request.POST.get('jam')
        if not all([date_str, time_str]):
            return JsonResponse({'success': False, 'message': 'Date and time are required'}, status=400)
        
        try:
            booking_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            booking_time = datetime.strptime(time_str, '%H:%M').time()
        except ValueError:
            return JsonResponse({'success': False, 'message': 'Invalid date/time format'}, status=400)
        
        doctor = get_object_or_404(DoctorProfile, pk=pk)
        
        # Prevent doctor self-booking
        if request.user == doctor.user:
            return JsonResponse({
                'success': False, 
                'message': 'Doctors cannot book appointments with themselves'
            }, status=400)
        
        # Get or create patient profile
        try:
            patient = PatientProfile.objects.get(user=request.user)
        except PatientProfile.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Complete your patient profile before booking'
            }, status=400)
        
        # Check for existing pending bookings with same doctor
        if Booking.objects.filter(dokter=doctor, pasien=patient, status='Menunggu').exists():
            return JsonResponse({
                'success': False,
                'message': f'You already have a pending appointment with Dr. {doctor.user.full_name}'
            }, status=400)
        
        # Check date is not in past
        now = timezone.now()
        if booking_date < now.date() or (booking_date == now.date() and booking_time < now.time()):
            return JsonResponse({
                'success': False,
                'message': 'Cannot book appointments in the past'
            }, status=400)
        
        # Check day availability
        booking_day = booking_date.strftime('%A')
        if booking_day not in doctor.practice_days:
            return JsonResponse({
                'success': False,
                'message': f'Dr. {doctor.user.full_name} is not available on {booking_day}s'
            }, status=400)
        
        # Check time slot availability
        if Booking.objects.filter(dokter=doctor, tanggal=booking_date, jam=time_str).exists():
            return JsonResponse({
                'success': False, 
                'message': 'This time slot is already booked'
            }, status=400)
        
        # Validate time is within doctor's working hours
        slot_start = datetime.combine(booking_date, doctor.start_time)
        slot_end = datetime.combine(booking_date, doctor.end_time)
        selected_slot = datetime.combine(booking_date, booking_time)
        
        if not (slot_start <= selected_slot < slot_end):
            return JsonResponse({
                'success': False,
                'message': f'Please select a time between {doctor.start_time.strftime("%H:%M")} and {doctor.end_time.strftime("%H:%M")}'
            }, status=400)
        
        # Create booking
        booking = Booking.objects.create(
            dokter=doctor,
            pasien=patient,
            tanggal=booking_date,
            jam=time_str,
            status='Menunggu'
        )
        
        return JsonResponse({
            'success': True,
            'booking_id': booking.id,
            'queue_number': booking.nomor_antrian,
            'time_slot': f"{time_str} - {(selected_slot + timedelta(minutes=30)).time().strftime('%H:%M')}",
            'doctor_name': doctor.user.full_name,
            'message': 'Appointment booked successfully'
        })
        
    except Exception as e:
        logger.error(f"Booking error: {str(e)}", exc_info=True)
        return JsonResponse({
            'success': False, 
            'message': 'An error occurred while processing your booking'
        }, status=400)