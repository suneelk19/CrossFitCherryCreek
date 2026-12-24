from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, OperationalError, transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from schedules.models import ClassSchedule
from .models import Reservation


@login_required
def reservation_list(request):
    now = timezone.localtime()
    schedules = ClassSchedule.objects.filter(
        is_active=True
    ).filter(
        Q(class_date__gt=now.date()) |
        Q(class_date=now.date(), end_time__gt=now.time())
    ).select_related('trainer', 'program').annotate(
        booked_count=Count(
            'reservations',
            filter=~Q(reservations__status='Cancelled')
        )
    ).order_by('class_date', 'start_time')

    user_booked_ids = set(
        Reservation.objects.filter(
            member=request.user
        ).exclude(status='Cancelled').values_list('class_schedule_id', flat=True)
    )

    schedule_items = [
        {
            'schedule': schedule,
            'spots_left': max(schedule.capacity - schedule.booked_count, 0),
            'is_full': schedule.booked_count >= schedule.capacity,
            'is_booked': schedule.id in user_booked_ids,
        }
        for schedule in schedules
    ]

    return render(
        request,
        'reservations/reservation_list.html',
        {'schedule_items': schedule_items}
    )


@login_required
@require_POST
def book_class(request, schedule_id):
    now = timezone.localtime()
    try:
        with transaction.atomic():
            schedule = get_object_or_404(
                ClassSchedule.objects.select_for_update(),
                Q(class_date__gt=now.date()) |
                Q(class_date=now.date(), end_time__gt=now.time()),
                id=schedule_id,
                is_active=True,
            )

            existing_reservation = Reservation.objects.filter(
                member=request.user,
                class_schedule=schedule
            ).first()

            if existing_reservation and existing_reservation.status != 'Cancelled':
                messages.warning(request, 'You have already booked this class.')
                return redirect('reservation_list')

            booked_count = Reservation.objects.filter(
                class_schedule=schedule
            ).exclude(status='Cancelled').count()

            if booked_count >= schedule.capacity:
                messages.error(request, 'Sorry, this class is full.')
                return redirect('reservation_list')

            if existing_reservation:
                existing_reservation.status = 'Confirmed'
                existing_reservation.save(update_fields=['status', 'updated_at'])
            else:
                Reservation.objects.create(
                    member=request.user,
                    class_schedule=schedule,
                    status='Confirmed'
                )
    except (IntegrityError, OperationalError):
        messages.error(request, 'Could not complete booking right now. Please try again.')
        return redirect('reservation_list')

    messages.success(request, 'Your class has been booked successfully!')
    return redirect('my_reservations')


@login_required
def my_reservations(request):
    reservations = Reservation.objects.filter(
        member=request.user
    ).select_related('class_schedule', 'class_schedule__trainer')

    return render(
        request,
        'reservations/my_reservations.html',
        {'reservations': reservations}
    )


@login_required
@require_POST
def cancel_reservation(request, reservation_id):
    reservation = get_object_or_404(
        Reservation.objects.select_related('class_schedule'),
        id=reservation_id,
        member=request.user
    )

    if reservation.status == 'Cancelled':
        messages.warning(request, 'This reservation is already cancelled.')
    elif reservation.class_schedule.is_past:
        messages.error(request, 'Past class reservations cannot be cancelled.')
    else:
        reservation.status = 'Cancelled'
        reservation.save(update_fields=['status', 'updated_at'])
        messages.success(request, 'Your reservation has been cancelled.')

    return redirect('my_reservations')
