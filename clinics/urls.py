from django.urls import path
from . import views

urlpatterns = [
    path('', views.clinic_list, name='clinic_list'),
    path('create/', views.clinic_create, name='clinic_create'),
    path('get-area-and-cities/', views.get_area_and_cities, name='get_area_and_cities'),
    path('search-clinics/', views.search_clinics, name='search_clinics'),
    path('<int:clinic_id>/edit/', views.edit_clinic, name='edit_clinic'),
    path('<int:clinic_id>/delete/', views.delete_clinic, name='delete_clinic'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('<int:clinic_id>/get-form/', views.get_clinic_form, name='get_clinic_form'),
    path('<int:clinic_id>/edit/', views.edit_clinic, name='edit_clinic'),  # giữ POST như cũ
]
