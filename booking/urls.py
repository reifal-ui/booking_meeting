from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Halaman Publik
    path('', views.dashboard, name='dashboard'),
    path('login/', views.user_login, name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Halaman User (harus login)
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('book/<int:room_id>/', views.create_booking, name='create_booking'),
    path('cancel/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
]