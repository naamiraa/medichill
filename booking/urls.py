from django.urls import path
from booking.views import * 

urlpatterns = [
    path('', landing_booking, name="landing_booking"),
    path('create_book/<int:pk>/', create_booking, name='create_book'),
    path('info_book/<int:pk>/', info_booking, name="info_book"),
    ]