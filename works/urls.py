from django.urls import path
from . import views

urlpatterns = [
    path('', views.work_list, name='work_list'),
    path('work/<int:pk>/', views.work_detail, name='work_detail'),
    path('create/', views.work_create, name='work_create'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('work/<int:pk>/like/', views.toggle_like, name='toggle_like'),
]