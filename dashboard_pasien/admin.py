from django.contrib import admin
from userprofile.models import CustomUser, DoctorProfile, PatientProfile

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'full_name', 'user_type', 'phone_number')
    list_filter = ('user_type',)
    search_fields = ('username', 'full_name', 'phone_number')

@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'speciality', 'medical_practice_license')
    search_fields = ('user__full_name', 'speciality', 'medical_practice_license')

@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'age', 'gender', 'height', 'weight', 'nickname')
    search_fields = ('user__full_name', 'nickname')

