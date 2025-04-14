from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from booking.models import Booking
from .models import MedicalRecord
from django.contrib import messages
from django.http import HttpResponseForbidden, HttpResponseNotAllowed
import logging
import re, html


logger = logging.getLogger(__name__)


def sanitize_input(value):
    if value is None:
        return ""
    value = value.strip()
    value = html.escape(value)  # Prevent HTML injection
    return value
def is_valid_text(text):
    # Hanya huruf, angka, spasi, koma, titik, dan strip diperbolehkan
    return bool(re.match(r'^[a-zA-Z0-9.,\-\s]+$', text))

@login_required
def dashboard_dokter(request):
    if request.user.user_type != "doctor":
        return HttpResponseForbidden("Kamu tidak punya akses ke halaman ini.")
    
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
    
    bookings_with_status.sort(key=lambda b: (b["form_status"] == "Selesai", b["booking"].tanggal, b["booking"].jam))

    return render(request, 'dashboard_dokter.html', {'bookings': bookings_with_status})

@login_required
def appointment_details(request, id):
    booking = get_object_or_404(Booking, id=id)

    if booking.dokter.user != request.user:
        logger.warning(
            f"Akses ilegal oleh user '{request.user.username}' ke rekam medis booking id={booking.id}"
        )
        return HttpResponseForbidden("Kamu tidak punya akses ke data ini.")

    if request.method not in ["GET", "POST"]:
        return HttpResponseNotAllowed(["GET", "POST"])

    medical_record, created = MedicalRecord.objects.get_or_create(booking=booking)
    field_errors = {}

    if request.method == "POST":
        disease = sanitize_input(request.POST.get("disease", ""))
        summary = sanitize_input(request.POST.get("summary", ""))
        treatment = sanitize_input(request.POST.get("treatment", ""))

        if not disease:
            field_errors["disease"] = "Field penyakit tidak boleh kosong."
        elif not is_valid_text(disease):
            field_errors["disease"] = "Field penyakit hanya boleh berisi huruf, angka, koma, titik, atau spasi."
        elif len(disease) > 255:
            field_errors["disease"] = "Nama penyakit terlalu panjang (maksimal 255 karakter)."

        if not summary:
            field_errors["summary"] = "Ringkasan pemeriksaan wajib diisi."
        elif not is_valid_text(summary):
            field_errors["summary"] = "Ringkasan hanya boleh berisi huruf, angka, koma, titik, atau spasi."

        if not treatment:
            field_errors["treatment"] = "Penanganan tidak boleh kosong."
        elif not is_valid_text(treatment):
            field_errors["treatment"] = "Penanganan hanya boleh berisi huruf, angka, koma, titik, atau spasi."

        if field_errors:
            # Tampilkan ulang form dengan data yang sudah diisi dan error-nya
            return render(request, "appointment_detail.html", {
                "booking": booking,
                "medical_record": medical_record,
                "field_errors": field_errors,
                "old": {
                    "disease": disease,
                    "summary": summary,
                    "treatment": treatment
                }
            })

        # Simpan data jika valid
        medical_record.disease = disease
        medical_record.summary = summary
        medical_record.treatment = treatment
        medical_record.save()

        booking.status = "Selesai"
        booking.save()

        return redirect("appointment_detail", id=id)

    return render(request, "appointment_detail.html", {
        "booking": booking,
        "medical_record": medical_record,
        "field_errors": field_errors,
        "old": {
            "disease": medical_record.disease,
            "summary": medical_record.summary,
            "treatment": medical_record.treatment
        }
    })
