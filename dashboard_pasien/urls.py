from django.urls import path
from .views import reservation_history, detail, my_reservation

app_name = 'dashboard_pasien'

urlpatterns = [
    path('detail/<int:id_booking>/', detail, name='detail'),
    path('reservation_history/', reservation_history, name='reservation_history'),
    path('my_reservation/', my_reservation, name='my_reservation'),
]