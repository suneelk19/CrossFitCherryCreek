from django.urls import path
from . import views

urlpatterns = [
    path('profile/', views.member_profile, name='member_profile'),
]