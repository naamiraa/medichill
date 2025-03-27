from django.shortcuts import get_object_or_404, redirect, render
from userprofile.models import CustomUser, DoctorProfile, PatientProfile
from booking.models import Booking

# Transaction history pasien
def reservation_history(request):
    try:
        patient = request.user.patientprofile
        booking_list = Booking.objects.filter(pasien=patient).order_by('-tanggal')
    except PatientProfile.DoesNotExist:
        booking_list = []

    return render(request, 'reservation_history.html', {'booking_list': booking_list})

# Detail transaction
def detail(request, id_booking):
    reservation = get_object_or_404(Booking, id_reservasi=id_booking)
    diagnosis = Booking.objects.filter(id_dokter=reservation.id_dokter, id_pasien=reservation.id_dokter.diagnosis.first().id_pasien).first()

    if not diagnosis:
        return redirect('detail_reservation', id_reservasi=id_booking)
    
    context = {
        'reservation': reservation,
        'diagnosis': diagnosis,
    }
    return render(request, 'detail_diagnostic.html', context)















# def transaction_history (request):
#     booking_list = Booking.objects.all().order_by('-waktu')
#     return render(request, 'reservation_history.html', {'booking_list': booking_list})

# def detail_reservation(request, id_reservasi):
#     reservation = get_object_or_404(Reservasi, id_reservasi=id_reservasi)
#     diagnosis = Diagnosis.objects.filter(id_dokter=reservation.id_dokter, id_pasien=reservation.id_dokter.diagnosis.first().id_pasien).first()

#     context = {
#         'reservation': reservation,
#         'diagnosis': diagnosis,
#     }
#     return render(request, 'detail_reservation.html', context)

# Khusus pasien tersebut
# def reservation_history(request, id_pasien):
#     reservasi_list = Reservasi.objects.filter(diagnosis__id_pasien=id_pasien).order_by('-waktu')
#     return render(request, 'reservation_history.html', {'reservasi_list': reservasi_list})