from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from attendance.models import Attendance
from programs.models import WorkoutPlan
from progress.models import FitnessProgress
from reservations.models import Reservation
from schedules.models import ClassSchedule
from .models import Trainer

User = get_user_model()


def get_active_trainer(user):
    if not user.is_authenticated:
        return None
    trainer = getattr(user, 'trainer_profile', None)
    if trainer and trainer.is_active:
        return trainer
    return None


def _require_trainer_or_staff(user):
    trainer = get_active_trainer(user)
    if trainer or user.is_staff:
        return trainer
    raise PermissionDenied('You must have a trainer or administrator account to access this page.')


def _authorized_member_ids(user, trainer):
    """Return set of user IDs a trainer is authorized to monitor."""
    if user.is_staff and not trainer:
        return set(User.objects.values_list('id', flat=True))
    if not trainer:
        return set()
    booked_ids = set(
        Reservation.objects.filter(
            class_schedule__trainer=trainer
        ).exclude(status='Cancelled').values_list('member_id', flat=True)
    )
    assigned_ids = set(
        WorkoutPlan.objects.filter(
            trainer=trainer,
            member__isnull=False
        ).values_list('member_id', flat=True)
    )
    return booked_ids | assigned_ids


def trainer_list(request):
    trainers = Trainer.objects.filter(is_active=True)

    return render(request, 'trainers/trainer_list.html', {'trainers': trainers})


def trainer_detail(request, pk):
    trainer = get_object_or_404(Trainer, pk=pk, is_active=True)
    now = timezone.localtime()
    upcoming_classes = ClassSchedule.objects.filter(
        trainer=trainer,
        is_active=True
    ).filter(
        Q(class_date__gt=now.date()) |
        Q(class_date=now.date(), end_time__gt=now.time())
    ).order_by('class_date', 'start_time')

    workout_plans = WorkoutPlan.objects.filter(
        trainer=trainer,
        is_active=True,
        member__isnull=True
    ).order_by('-created_at')

    return render(request, 'trainers/trainer_detail.html', {
        'trainer': trainer,
        'upcoming_classes': upcoming_classes,
        'workout_plans': workout_plans,
    })


@login_required
def trainer_dashboard(request):
    trainer = _require_trainer_or_staff(request.user)

    if trainer:
        schedules = ClassSchedule.objects.filter(trainer=trainer).order_by('class_date', 'start_time')
        workout_plans = WorkoutPlan.objects.filter(trainer=trainer).select_related('member', 'program')
        authorized_ids = _authorized_member_ids(request.user, trainer)
    else:
        schedules = ClassSchedule.objects.all().order_by('class_date', 'start_time')
        workout_plans = WorkoutPlan.objects.all().select_related('member', 'program', 'trainer')
        authorized_ids = _authorized_member_ids(request.user, None)

    now = timezone.localtime()
    upcoming_schedules = schedules.filter(
        Q(class_date__gt=now.date()) |
        Q(class_date=now.date(), end_time__gt=now.time())
    )
    past_schedules = schedules.exclude(id__in=upcoming_schedules.values_list('id', flat=True)).order_by('-class_date', '-start_time')[:10]

    assigned_members = User.objects.filter(id__in=authorized_ids).select_related('member_profile').order_by('username')

    return render(request, 'trainers/trainer_dashboard.html', {
        'trainer': trainer,
        'upcoming_schedules': upcoming_schedules,
        'past_schedules': past_schedules,
        'workout_plans': workout_plans,
        'assigned_members': assigned_members,
    })


@login_required
def manage_schedule_attendance(request, schedule_id):
    trainer = _require_trainer_or_staff(request.user)

    if trainer and not request.user.is_staff:
        schedule = get_object_or_404(ClassSchedule, pk=schedule_id, trainer=trainer)
    else:
        schedule = get_object_or_404(ClassSchedule, pk=schedule_id)

    reservations = Reservation.objects.filter(
        class_schedule=schedule
    ).exclude(status='Cancelled').select_related('member').order_by('member__username')

    if request.method == 'POST':
        updated = 0
        for res in reservations:
            status_val = request.POST.get(f'status_{res.member_id}')
            if status_val in ('Present', 'Absent'):
                notes_val = request.POST.get(f'notes_{res.member_id}', '').strip()
                Attendance.objects.update_or_create(
                    member=res.member,
                    attendance_date=schedule.class_date,
                    defaults={
                        'class_schedule': schedule,
                        'marked_by': request.user,
                        'status': status_val,
                        'check_in_time': timezone.localtime().time() if status_val == 'Present' else None,
                        'notes': notes_val,
                    }
                )
                updated += 1
        messages.success(request, f'Attendance saved for {updated} member(s).')
        return redirect('manage_schedule_attendance', schedule_id=schedule.id)

    existing_attendance = {
        att.member_id: att
        for att in Attendance.objects.filter(
            attendance_date=schedule.class_date,
            member_id__in=[r.member_id for r in reservations]
        )
    }

    rows = [
        {'reservation': res, 'attendance': existing_attendance.get(res.member_id)}
        for res in reservations
    ]

    return render(request, 'trainers/manage_attendance.html', {
        'schedule': schedule,
        'rows': rows,
    })


@login_required
def trainer_member_performance(request, member_id):
    trainer = _require_trainer_or_staff(request.user)
    authorized_ids = _authorized_member_ids(request.user, trainer)

    if member_id not in authorized_ids:
        raise PermissionDenied('You are not authorized to view this member\'s performance.')

    member_user = get_object_or_404(User, pk=member_id)
    progress_records = FitnessProgress.objects.filter(member=member_user).order_by('-recorded_date', '-created_at')
    attendance_records = Attendance.objects.filter(member=member_user).select_related('class_schedule').order_by('-attendance_date')
    total_attendance = attendance_records.count()
    total_present = attendance_records.filter(status='Present').count()
    attendance_rate = round((total_present / total_attendance) * 100, 1) if total_attendance else 0

    member_workouts = WorkoutPlan.objects.filter(member=member_user).order_by('-created_at')
    if trainer and not request.user.is_staff:
        member_workouts = member_workouts.filter(trainer=trainer)

    return render(request, 'trainers/member_performance.html', {
        'trainer': trainer,
        'member_user': member_user,
        'progress_records': progress_records,
        'attendance_records': attendance_records,
        'total_present': total_present,
        'total_attendance': total_attendance,
        'attendance_rate': attendance_rate,
        'member_workouts': member_workouts,
    })
