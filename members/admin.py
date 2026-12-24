from django.contrib import admin
from .models import MembershipPlan, MemberProfile


@admin.register(MembershipPlan)
class MembershipPlanAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'plan_type',
        'duration_days',
        'price',
        'is_active',
    )

    list_filter = (
        'plan_type',
        'is_active',
    )

    search_fields = ('name',)

    list_editable = ('is_active',)


@admin.register(MemberProfile)
class MemberProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'phone',
        'membership_plan',
        'membership_start',
        'membership_end',
    )

    list_filter = ('membership_plan',)

    search_fields = (
        'user__username',
        'user__first_name',
        'user__last_name',
        'phone',
    )