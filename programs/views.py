from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from schedules.models import ClassSchedule
from trainers.views import get_active_trainer
from .forms import WorkoutExerciseFormSet, WorkoutPlanForm
from .models import FitnessProgram, WorkoutPlan


def program_list(request):
    difficulty = request.GET.get('difficulty', '').strip()
    programs = FitnessProgram.objects.filter(is_active=True)
    if difficulty in ('Beginner', 'Intermediate', 'Advanced'):
        programs = programs.filter(difficulty=difficulty)

    return render(request, 'programs/program_list.html', {
        'programs': programs,
        'selected_difficulty': difficulty,
    })


def program_detail(request, pk):
    program = get_object_or_404(FitnessProgram, pk=pk, is_active=True)
    now = timezone.localtime()
    upcoming_classes = ClassSchedule.objects.filter(
        program=program,
        is_active=True
    ).filter(
        Q(class_date__gt=now.date()) |
        Q(class_date=now.date(), end_time__gt=now.time())
    ).select_related('trainer').order_by('class_date', 'start_time')

    public_workouts = WorkoutPlan.objects.filter(
        program=program,
        is_active=True,
        member__isnull=True
    ).select_related('trainer')

    return render(request, 'programs/program_detail.html', {
        'program': program,
        'upcoming_classes': upcoming_classes,
        'public_workouts': public_workouts,
    })


@login_required
def workout_list(request):
    trainer = get_active_trainer(request.user)
    if request.user.is_staff:
        workouts = WorkoutPlan.objects.all().select_related('program', 'trainer', 'member')
    elif trainer:
        workouts = WorkoutPlan.objects.filter(
            Q(trainer=trainer) | Q(member__isnull=True, is_active=True)
        ).select_related('program', 'trainer', 'member').distinct()
    else:
        workouts = WorkoutPlan.objects.filter(
            is_active=True
        ).filter(
            Q(member=request.user) | Q(member__isnull=True)
        ).select_related('program', 'trainer', 'member')

    return render(request, 'programs/workout_list.html', {
        'workouts': workouts,
        'can_manage_workouts': bool(trainer or request.user.is_staff),
    })


@login_required
def workout_detail(request, pk):
    workout = get_object_or_404(
        WorkoutPlan.objects.select_related('program', 'trainer', 'member').prefetch_related('exercises'),
        pk=pk
    )
    trainer = get_active_trainer(request.user)

    is_owner = workout.member_id == request.user.id
    is_assigned_trainer = bool(trainer and workout.trainer_id == trainer.id)
    is_public = workout.is_active and workout.member_id is None

    if not (request.user.is_staff or is_assigned_trainer or is_owner or is_public):
        raise PermissionDenied('You do not have permission to view this workout plan.')

    can_edit = bool(request.user.is_staff or is_assigned_trainer)

    return render(request, 'programs/workout_detail.html', {
        'workout': workout,
        'can_edit': can_edit,
    })


@login_required
def workout_create(request):
    trainer = get_active_trainer(request.user)
    if not (trainer or request.user.is_staff):
        raise PermissionDenied('Only trainers and administrators can create workout plans.')

    if request.method == 'POST':
        form = WorkoutPlanForm(request.POST)
        formset = WorkoutExerciseFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            workout = form.save(commit=False)
            if trainer:
                workout.trainer = trainer
            workout.save()
            formset.instance = workout
            formset.save()
            messages.success(request, 'Workout plan created successfully!')
            return redirect('workout_detail', pk=workout.pk)
    else:
        form = WorkoutPlanForm()
        formset = WorkoutExerciseFormSet()

    return render(request, 'programs/workout_form.html', {
        'form': form,
        'formset': formset,
        'is_edit': False,
    })


@login_required
def workout_edit(request, pk):
    workout = get_object_or_404(WorkoutPlan, pk=pk)
    trainer = get_active_trainer(request.user)
    if not (request.user.is_staff or (trainer and workout.trainer_id == trainer.id)):
        raise PermissionDenied('You are not authorized to edit this workout plan.')

    if request.method == 'POST':
        form = WorkoutPlanForm(request.POST, instance=workout)
        formset = WorkoutExerciseFormSet(request.POST, instance=workout)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, 'Workout plan updated successfully!')
            return redirect('workout_detail', pk=workout.pk)
    else:
        form = WorkoutPlanForm(instance=workout)
        formset = WorkoutExerciseFormSet(instance=workout)

    return render(request, 'programs/workout_form.html', {
        'form': form,
        'formset': formset,
        'workout': workout,
        'is_edit': True,
    })


@login_required
@require_POST
def workout_delete(request, pk):
    workout = get_object_or_404(WorkoutPlan, pk=pk)
    trainer = get_active_trainer(request.user)
    if not (request.user.is_staff or (trainer and workout.trainer_id == trainer.id)):
        raise PermissionDenied('You are not authorized to delete this workout plan.')

    workout.delete()
    messages.success(request, 'Workout plan deleted successfully.')
    return redirect('workout_list')
