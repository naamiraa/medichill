import logging
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from .models import ChatMessage
from dashboard_dokter.models import MedicalRecord
from booking.models import Booking
from .forms import ChatForm
from django.contrib.auth.decorators import login_required

logger = logging.getLogger(__name__)

@login_required
def chat_view(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if request.user != booking.pasien.user and request.user != booking.dokter.user:
        logger.warning(
            f"Akses tidak sah: User '{request.user}' mencoba akses chat booking ID {booking.id}"
        )
        return HttpResponseForbidden("You do not have access to this chat.")
    chat_messages = ChatMessage.objects.filter(booking=booking).order_by('timestamp')

    medical_record = None
    if booking.status.lower() == 'selesai':
        try:
            medical_record = MedicalRecord.objects.get(booking=booking)
        except MedicalRecord.DoesNotExist:
            medical_record = None

    form = None
    if booking.status.lower() != 'selesai':
        if request.method == 'POST':
            if booking.status.lower() == 'selesai':
                return HttpResponseForbidden("Consultation has ended. You cannot send messages.")
            form = ChatForm(request.POST)
            if form.is_valid():
                message = form.save(commit=False)
                message.sender = request.user
                message.booking = booking
                message.save()
                return redirect('chat_view', booking_id=booking.id)
            else:
                print(form.errors)
        else:
            form = ChatForm()

    context = {
        'booking': booking,
        'chat_messages': chat_messages,
        'form': form,
        'medical_record': medical_record,
    }
    return render(request, 'chat_room.html', context)
