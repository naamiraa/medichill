from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from booking.models import Booking
from .models import MedicalRecord
from django.contrib import messages

@login_required
def dashboard_dokter(request):
    bookings = Booking.objects.filter(dokter__user=request.user)
    
    bookings_with_status = []
    
    for booking in bookings:
        form_status = "Belum Diisi"
        try:
            medical_record = booking.medicalrecord  
            if medical_record.disease and medical_record.summary and medical_record.treatment:
                form_status = "Selesai"
        except MedicalRecord.DoesNotExist:
            pass
        
        bookings_with_status.append({
            "booking": booking,
            "form_status": form_status
        })
    
    # Urutkan: yang "Selesai" ditaruh di bawah
    bookings_with_status.sort(key=lambda b: (b["form_status"] == "Selesai", b["booking"].tanggal, b["booking"].jam))

    return render(request, 'dashboard_dokter.html', {'bookings': bookings_with_status})


def appointment_details(request, id):
    booking = get_object_or_404(Booking, id=id)
    
    medical_record, created = MedicalRecord.objects.get_or_create(booking=booking)

    if request.method == "POST":
        medical_record.disease = request.POST.get("disease", "")
        medical_record.summary = request.POST.get("summary", "")
        medical_record.treatment = request.POST.get("treatment", "")
        medical_record.save()

        # UPDATE status booking jadi "Selesai" setelah submit
        booking.status = "Selesai"
        booking.save()

        return redirect("appointment_detail", id=id)  

    return render(request, "appointment_detail.html", {
        "booking": booking,
        "medical_record": medical_record,
    })

