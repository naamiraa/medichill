from django.urls import path
from .views import reservation_history, detail

app_name = 'dashboard_pasien'

urlpatterns = [
    path('detail/<int:id_reservasi>/', detail, name='detail'),
    path('reservation_history/', reservation_history, name='reservation_history'),
]