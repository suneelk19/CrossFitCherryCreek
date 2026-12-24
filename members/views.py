from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q

from accounts.forms import MemberUserUpdateForm
from attendance.models import Attendance
from programs.models import WorkoutPlan
from reservations.models import Reservation
from .models import MemberProfile, MembershipPlan
from .forms import MemberProfileForm


@login_required
def member_profile(request):

    profile, _ = MemberProfile.objects.select_related('membership_plan').get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        user_form = MemberUserUpdateForm(request.POST, instance=request.user)
        form = MemberProfileForm(request.POST, instance=profile)

        if user_form.is_valid() and form.is_valid():
            user_form.save()
            form.save()

            messages.success(
                request,
                'Your profile has been updated successfully!'
            )

            return redirect('member_profile')

    else:
        user_form = MemberUserUpdateForm(instance=request.user)
        form = MemberProfileForm(instance=profile)

    active_reservations_count = Reservation.objects.filter(
        member=request.user
    ).exclude(status='Cancelled').count()

    present_count = Attendance.objects.filter(
        member=request.user,
        status='Present'
    ).count()

    workout_plans_count = WorkoutPlan.objects.filter(
        is_active=True
    ).filter(
        Q(member=request.user) | Q(member__isnull=True)
    ).count()

    membership_plans = MembershipPlan.objects.filter(is_active=True)

    context = {
        'profile': profile,
        'user_form': user_form,
        'form': form,
        'active_reservations_count': active_reservations_count,
        'present_count': present_count,
        'workout_plans_count': workout_plans_count,
        'membership_plans': membership_plans,
    }

    return render(
        request,
        'members/profile.html',
        context
    )