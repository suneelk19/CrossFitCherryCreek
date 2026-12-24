from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Attendance


@login_required
def my_attendance(request):

    attendance_records = Attendance.objects.filter(
        member=request.user
    ).select_related('class_schedule').order_by('-attendance_date', '-check_in_time')

    total_records = attendance_records.count()
    total_present = attendance_records.filter(status='Present').count()
    total_absent = attendance_records.filter(status='Absent').count()
    attendance_rate = round((total_present / total_records) * 100, 1) if total_records else 0

    context = {
        'attendance_records': attendance_records,
        'total_records': total_records,
        'total_present': total_present,
        'total_absent': total_absent,
        'attendance_rate': attendance_rate,
    }

    return render(
        request,
        'attendance/my_attendance.html',
        context
    )
