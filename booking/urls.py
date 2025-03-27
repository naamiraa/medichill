from django.urls import path
from booking.views import * 

urlpatterns = [
    path('', landing_booking, name="landing_booking"),
    path('create_book/<int:pk>/', create_booking, name='create_book'),
    path('info_book/<int:pk>/', info_booking, name="info_book"),
    #     path('doctor/register/', doctor_register, name='doctor_register'),
    # path('doctor/login/', doctor_login, name='doctor_login'),
    
    # # Patient URLs
    # path('patient/register/', patient_register, name='patient_register'),
    # path('patient/login/', patient_login, name='patient_login'),
    
    # # Common URLs
    # path('logout/', custom_logout, name='logout'),
    
    # # Dashboard URLs
    # path('doctor/dashboard/', doctor_dashboard, name='doctor_dashboard'),
    # path('patient/dashboard/', patient_dashboard, name='patient_dashboard'),
    ]