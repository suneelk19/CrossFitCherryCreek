from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login

from .forms import MemberRegistrationForm
from members.models import MemberProfile


def register(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = MemberRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            MemberProfile.objects.get_or_create(user=user)

            login(request, user)

            messages.success(
                request,
                'Your account has been created successfully!'
            )

            return redirect('home')

    else:
        form = MemberRegistrationForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )