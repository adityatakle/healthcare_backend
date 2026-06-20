from django.urls import path
from . import views

urlpatterns = [
    # Auth APIs
    path('api/auth/register/', views.register_user, name='register'),
    path('api/auth/login/', views.login_user, name='login'),

    # Patient APIs
    path('api/patients/', views.manage_patients, name='manage_patients'),
    path('api/patients/<int:id>/', views.patient_detail, name='patient_detail'),

    # Doctor APIs
    path('api/doctors/', views.manage_doctors, name='manage_doctors'),
    path('api/doctors/<int:id>/', views.doctor_detail, name='doctor_detail'),

    # Mapping APIs
    path('api/mappings/', views.manage_mappings, name='manage_mappings'),
    path('api/mappings/<int:id>/', views.mapping_detail, name='mapping_detail'),
]