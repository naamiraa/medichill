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
        return JsonResponse({'success': False, 'message': 'Invalid method'}, status=405)
    
    try:
        tanggal_str = request.POST.get('tanggal')
        jam_str = request.POST.get('jam')
        if not all([tanggal_str, jam_str]):
            return JsonResponse({'success': False, 'message': 'Tanggal dan jam harus diisi'}, status=400)
        
        tanggal = datetime.strptime(tanggal_str, '%Y-%m-%d').date()
        jam = datetime.strptime(jam_str, '%H:%M').time()
        
        doctor = get_object_or_404(DoctorProfile, pk=pk)
        
        # Check if the selected date is one of the doctor's working days
        selected_day = tanggal.strftime('%A')  # Gets the day name (e.g., 'Monday')
        if selected_day not in doctor.practice_days:
            return JsonResponse({
                'success': False,
                'message': f'Doctor is not available on {selected_day}. Available days: {", ".join(doctor.practice_days)}'
            }, status=400)
        
        pasien = PatientProfile.objects.get(user=request.user)
        
        if Booking.objects.filter(dokter=doctor, pasien=pasien, status='Menunggu').exists():
            return JsonResponse({
                'success': False,
                'message': f'Anda sudah memiliki jadwal dengan dr. {doctor.user.full_name}'
            }, status=400)

        # Check for existing booking in this time slot
        if Booking.objects.filter(dokter=doctor, tanggal=tanggal, jam=jam_str).exists():
            return JsonResponse({'success': False, 'message': 'Slot waktu sudah dipesan'}, status=400)
        
        # Create the booking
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
            'jam_display': f"{jam.strftime('%H:%M')} - {(datetime.combine(tanggal, jam) + timedelta(minutes=30)).time().strftime('%H:%M')}",
            'dokter_name': doctor.user.full_name
        })
    except Exception as e:
        logger.error(f"Booking error: {str(e)}", exc_info=True)
        return JsonResponse({'success': False, 'message': 'Terjadi kesalahan dalam pembuatan jadwal booking'}, status=400)
    