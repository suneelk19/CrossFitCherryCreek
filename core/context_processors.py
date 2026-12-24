def role_flags(request):
    user = getattr(request, 'user', None)
    is_trainer = False
    if user and user.is_authenticated:
        trainer = getattr(user, 'trainer_profile', None)
        is_trainer = bool(trainer and trainer.is_active)
    return {
        'is_trainer_user': is_trainer,
    }

