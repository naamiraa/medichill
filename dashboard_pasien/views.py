from django.shortcuts import get_object_or_404, redirect, render
from .models import Reservasi, Diagnosis

# def detail_reservation(request, id_reservasi):
#     reservation = get_object_or_404(Reservasi, id_reservasi=id_reservasi)
#     diagnosis = Diagnosis.objects.filter(id_dokter=reservation.id_dokter, id_pasien=reservation.id_dokter.diagnosis.first().id_pasien).first()

#     context = {
#         'reservation': reservation,
#         'diagnosis': diagnosis,
#     }
#     return render(request, 'detail_reservation.html', context)

def detail(request, id_reservasi):
    reservation = get_object_or_404(Reservasi, id_reservasi=id_reservasi)
    diagnosis = Diagnosis.objects.filter(id_dokter=reservation.id_dokter, id_pasien=reservation.id_dokter.diagnosis.first().id_pasien).first()

    if not diagnosis:
        return redirect('detail_reservation', id_reservasi=id_reservasi)
    
    context = {
        'reservation': reservation,
        'diagnosis': diagnosis,
    }
    return render(request, 'detail_diagnostic.html', context)

def reservation_history (request):
    reservasi_list = Reservasi.objects.all().order_by('-waktu')
    return render(request, 'reservation_history.html', {'reservasi_list': reservasi_list})

# Khusus pasien tersebut
# def reservation_history(request, id_pasien):
#     reservasi_list = Reservasi.objects.filter(diagnosis__id_pasien=id_pasien).order_by('-waktu')
#     return render(request, 'reservation_history.html', {'reservasi_list': reservasi_list})