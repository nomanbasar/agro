from django.urls import path
from . import views

urlpatterns = [
    path('', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('farmer/', views.farmer_panel, name='farmer_panel'),
    path('buyer/', views.buyer_panel, name='buyer_panel'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),
]