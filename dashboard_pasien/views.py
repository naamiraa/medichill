from django.http import Http404, HttpResponseNotFound
from django.shortcuts import get_object_or_404, redirect, render
from userprofile.models import PatientProfile
from booking.models import Booking
from dashboard_dokter.models import MedicalRecord
from django.contrib.auth.decorators import login_required

# Transaction history pasien
@login_required(login_url='login')
def reservation_history(request):
    try:
        patient = PatientProfile.objects.get(user=request.user)
        booking_list = Booking.objects.filter(pasien=patient).order_by('-tanggal', 'jam')
    except PatientProfile.DoesNotExist:
        return HttpResponseNotFound("Not found")

    return render(request, 'reservation_history.html', {'booking_list': booking_list})

@login_required(login_url='login')
def my_reservation(request):
    try:
        patient = PatientProfile.objects.get(user=request.user)
        booking_list = Booking.objects.filter(pasien=patient, status="Menunggu").order_by('tanggal', 'jam')
    except PatientProfile.DoesNotExist:
        return HttpResponseNotFound("Not found")

    return render(request, 'reservation_history.html', {'booking_list': booking_list})

# Detail transaction
@login_required(login_url='login')
def detail(request, id_booking):
    try:
        patient = PatientProfile.objects.get(user=request.user)
    except PatientProfile.DoesNotExist:
        raise Http404("Patient not found")

    booking = get_object_or_404(Booking, id=id_booking, pasien=patient)

    try:
        medical_record = booking.medicalrecord
        return render(
            request,
            'detail_diagnostic.html',
            {'booking': booking, 'medical_record': medical_record}
        )
    except MedicalRecord.DoesNotExist:
        return render(
            request,
            'detail_reservation.html',
            {'booking': booking}
        )