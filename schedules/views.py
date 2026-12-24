from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from programs.models import FitnessProgram
from trainers.models import Trainer
from .models import ClassSchedule


def schedule_list(request):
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

    program_id = request.GET.get('program', '').strip()
    trainer_id = request.GET.get('trainer', '').strip()
    if program_id.isdigit():
        schedules = schedules.filter(program_id=int(program_id))
    if trainer_id.isdigit():
        schedules = schedules.filter(trainer_id=int(trainer_id))

    context = {
        'schedules': schedules,
        'programs': FitnessProgram.objects.filter(is_active=True),
        'trainers': Trainer.objects.filter(is_active=True),
        'selected_program': program_id,
        'selected_trainer': trainer_id,
    }

    return render(request, 'schedules/schedule_list.html', context)


def schedule_detail(request, pk):
    schedule = get_object_or_404(
        ClassSchedule.objects.select_related('trainer', 'program').annotate(
            booked_count=Count(
                'reservations',
                filter=~Q(reservations__status='Cancelled')
            )
        ),
        pk=pk,
        is_active=True
    )
    spots_left = max(schedule.capacity - schedule.booked_count, 0)
    already_booked = False
    if request.user.is_authenticated:
        already_booked = schedule.reservations.filter(
            member=request.user
        ).exclude(status='Cancelled').exists()

    return render(request, 'schedules/schedule_detail.html', {
        'schedule': schedule,
        'spots_left': spots_left,
        'already_booked': already_booked,
    })
