from django.urls import path
from .views import appointment_details, dashboard_dokter

urlpatterns = [
    path('appointment/<int:id>/', appointment_details, name='appointment_detail'),
    path('dashboard_dokter/', dashboard_dokter, name='dashboard_dokter'),
]
