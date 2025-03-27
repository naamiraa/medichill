from django.urls import path
from .views import doctor_register, landing_page, register_view, login_view, logout_view
from .views import edit_doctor_profile, edit_patient_profile, profile_view

urlpatterns = [
    path('', landing_page, name='landing_page'),
    path('register/', register_view, name='register'),
    path('register-doctor/', doctor_register, name='doctor_register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('profile/', profile_view, name='profile'),
    path('edit/patient/', edit_patient_profile, name='edit_patient_profile'),
    path('edit/doctor/', edit_doctor_profile, name='edit_doctor_profile'),
]