from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from trainers.models import Trainer
from .models import FitnessProgram, WorkoutExercise, WorkoutPlan

User = get_user_model()


class ProgramsAndWorkoutsTests(TestCase):
    def setUp(self):
        self.trainer_user = User.objects.create_user('coach', 'coach@example.com', 'StrongPass123!')
        self.member1 = User.objects.create_user('mem1', 'm1@example.com', 'StrongPass123!')
        self.member2 = User.objects.create_user('mem2', 'm2@example.com', 'StrongPass123!')
        self.trainer = Trainer.objects.create(
            user=self.trainer_user, trainer_name='Coach Dan', email='dan@example.com',
            phone='5552223333', specialization='Olympic Lifting', experience_years=7
        )
        self.program = FitnessProgram.objects.create(
            title='Oly Foundations', description='Snatch and Clean basics', duration_weeks=6, difficulty='Intermediate'
        )
        self.private_plan = WorkoutPlan.objects.create(
            title='Dan Private Plan', description='Member specific', program=self.program,
            trainer=self.trainer, member=self.member1
        )
        WorkoutExercise.objects.create(workout_plan=self.private_plan, exercise_name='Back Squat', sets=5, reps='5')
        self.public_plan = WorkoutPlan.objects.create(
            title='Open Gym WOD', description='General workout', program=self.program,
            trainer=self.trainer, member=None
        )

    def test_program_list_filter_and_detail(self):
        resp = self.client.get(reverse('program_list') + '?difficulty=Intermediate')
        self.assertContains(resp, 'Oly Foundations')
        detail = self.client.get(reverse('program_detail', args=[self.program.pk]))
        self.assertContains(detail, 'Open Gym WOD')

    def test_workout_access_control_prevents_idor(self):
        self.client.force_login(self.member2)
        self.assertEqual(self.client.get(reverse('workout_detail', args=[self.private_plan.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse('workout_detail', args=[self.public_plan.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('workout_create')).status_code, 403)

        self.client.force_login(self.member1)
        self.assertContains(self.client.get(reverse('workout_detail', args=[self.private_plan.pk])), 'Back Squat')

    def test_trainer_can_create_edit_and_delete_workout_plan(self):
        self.client.force_login(self.trainer_user)
        create_resp = self.client.post(reverse('workout_create'), {
            'title': 'New Strength Block',
            'description': 'Progressive overload',
            'program': self.program.pk,
            'member': self.member1.pk,
            'difficulty': 'Intermediate',
            'duration_minutes': 60,
            'is_active': 'on',
            'exercises-TOTAL_FORMS': '1',
            'exercises-INITIAL_FORMS': '0',
            'exercises-MIN_NUM_FORMS': '0',
            'exercises-MAX_NUM_FORMS': '1000',
            'exercises-0-order': '1',
            'exercises-0-exercise_name': 'Deadlift',
            'exercises-0-sets': '4',
            'exercises-0-reps': '6',
            'exercises-0-rest_seconds': '90',
            'exercises-0-notes': 'Flat back',
        })
        self.assertEqual(create_resp.status_code, 302)
        plan = WorkoutPlan.objects.get(title='New Strength Block')
        self.assertEqual(plan.exercises.count(), 1)
        self.assertEqual(self.client.post(reverse('workout_delete', args=[plan.pk])).status_code, 302)
        self.assertFalse(WorkoutPlan.objects.filter(pk=plan.pk).exists())
