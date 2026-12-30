from django.db.models import Count, Q
from django.shortcuts import render
from django.utils import timezone

from programs.models import FitnessProgram
from schedules.models import ClassSchedule
from trainers.models import Trainer


def home(request):
    now = timezone.localtime()
    featured_programs = FitnessProgram.objects.filter(is_active=True)[:3]
    featured_trainers = Trainer.objects.filter(is_active=True)[:3]
    upcoming_classes = ClassSchedule.objects.filter(
        is_active=True
    ).filter(
        Q(class_date__gt=now.date()) |
        Q(class_date=now.date(), end_time__gt=now.time())
    ).select_related('trainer', 'program').annotate(
        active_bookings=Count(
            'reservations',
            filter=~Q(reservations__status='Cancelled')
        )
    ).order_by('class_date', 'start_time')[:3]

    return render(request, 'home.html', {
        'featured_programs': featured_programs,
        'featured_trainers': featured_trainers,
        'upcoming_classes': upcoming_classes,
        'program_count': FitnessProgram.objects.filter(is_active=True).count(),
        'trainer_count': Trainer.objects.filter(is_active=True).count(),
        'class_count': upcoming_classes.count(),
    })


def about(request):
    return render(request, 'about.html')


def contact(request):
    return render(request, 'contact.html')