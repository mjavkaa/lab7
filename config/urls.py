from booking.admin import hotel_admin
from django.contrib.auth import views as auth_views
from django.urls import path
from booking import views
urlpatterns = [
    path('admin/', hotel_admin.urls),
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='form.html', extra_context={'title': 'Вход'}), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('book/<int:pk>/', views.book, name='book'),
    path('my/', views.my_bookings, name='my_bookings'),
    path('cancel/<int:pk>/', views.cancel, name='cancel'),
]
