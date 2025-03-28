from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from userprofile.models import PatientProfile
from booking.models import Booking
from dashboard_dokter.models import MedicalRecord

# Transaction history pasien
def reservation_history(request):
    if request.user.user_type in ['doctor', 'dokter']:
        raise Http404("Page not found")

    try:
        patient = request.user.patientprofile
        booking_list = Booking.objects.filter(pasien=patient).order_by('-id')
    except PatientProfile.DoesNotExist:
        booking_list = []

    return render(request, 'reservation_history.html', {'booking_list': booking_list})

# Detail transaction
def detail(request, id_booking):
    if request.user.user_type in ['doctor', 'dokter']:
        raise Http404("Page not found")
    
    booking = get_object_or_404(Booking, id=id_booking)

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