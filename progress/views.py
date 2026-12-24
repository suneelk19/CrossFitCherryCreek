from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import FitnessProgressForm
from .models import FitnessProgress


@login_required
def progress_list(request):

    if request.method == 'POST':
        form = FitnessProgressForm(request.POST)

        if form.is_valid():
            progress = form.save(commit=False)
            progress.member = request.user
            progress.save()

            messages.success(
                request,
                'Your fitness progress has been saved successfully!'
            )

            return redirect('progress_list')

    else:
        form = FitnessProgressForm()

    progress_records = FitnessProgress.objects.filter(
        member=request.user
    ).order_by('-recorded_date', '-created_at')

    chronological = list(progress_records.order_by('recorded_date', 'created_at'))
    chart_labels = [rec.recorded_date.strftime('%d %b %Y') for rec in chronological]
    chart_weights = [float(rec.weight) for rec in chronological]
    chart_body_fat = [
        float(rec.body_fat_percentage) if rec.body_fat_percentage is not None else None
        for rec in chronological
    ]

    latest_record = chronological[-1] if chronological else None
    first_record = chronological[0] if chronological else None
    weight_change = (
        round(float(latest_record.weight - first_record.weight), 2)
        if latest_record and first_record and len(chronological) >= 2
        else None
    )

    context = {
        'form': form,
        'progress_records': progress_records,
        'latest_record': latest_record,
        'weight_change': weight_change,
        'total_entries': len(chronological),
        'chart_data': {
            'labels': chart_labels,
            'weights': chart_weights,
            'bodyFat': chart_body_fat,
        },
    }

    return render(
        request,
        'progress/progress_list.html',
        context
    )


@login_required
def edit_progress(request, pk):
    record = get_object_or_404(FitnessProgress, pk=pk, member=request.user)

    if request.method == 'POST':
        form = FitnessProgressForm(request.POST, instance=record)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your progress record has been updated.')
            return redirect('progress_list')
    else:
        form = FitnessProgressForm(instance=record)

    return render(request, 'progress/progress_edit.html', {
        'form': form,
        'record': record,
    })


@login_required
@require_POST
def delete_progress(request, pk):
    record = get_object_or_404(FitnessProgress, pk=pk, member=request.user)
    record.delete()
    messages.success(request, 'Your progress record has been deleted.')
    return redirect('progress_list')
