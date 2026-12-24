from django.urls import path
from . import views

urlpatterns = [
    path('', views.progress_list, name='progress_list'),
    path('<int:pk>/edit/', views.edit_progress, name='edit_progress'),
    path('<int:pk>/delete/', views.delete_progress, name='delete_progress'),
]
