from django.urls import path
from . import views

urlpatterns = [
    path('', views.reservation_list, name='reservation_list'),
    path('book/<int:schedule_id>/', views.book_class, name='book_class'),
    path('my-reservations/', views.my_reservations, name='my_reservations'),
    path(
        'cancel/<int:reservation_id>/',
        views.cancel_reservation,
        name='cancel_reservation'
    ),
]