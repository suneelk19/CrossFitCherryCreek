from django.urls import path
from . import views

urlpatterns = [
    path('', views.trainer_list, name='trainer_list'),
    path('dashboard/', views.trainer_dashboard, name='trainer_dashboard'),
    path('<int:pk>/', views.trainer_detail, name='trainer_detail'),
    path(
        'schedules/<int:schedule_id>/attendance/',
        views.manage_schedule_attendance,
        name='manage_schedule_attendance'
    ),
    path(
        'members/<int:member_id>/performance/',
        views.trainer_member_performance,
        name='trainer_member_performance'
    ),
]
