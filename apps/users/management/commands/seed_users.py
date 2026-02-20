from django.core.management.base import BaseCommand
from apps.users.models import User
from apps.authorization.models import Role


class Command(BaseCommand):
    help = 'Seed database with test users'

    def handle(self, *args, **options):
        test_users = [
            {
                'email': 'admin@example.com',
                'password': 'admin123',
                'first_name': 'Админ',
                'last_name': 'Админов',
                'patronymic': 'Админович',
                'role_name': 'admin',
            },
            {
                'email': 'manager@example.com',
                'password': 'manager123',
                'first_name': 'Менеджер',
                'last_name': 'Менеджеров',
                'patronymic': 'Менеджерович',
                'role_name': 'manager',
            },
            {
                'email': 'user@example.com',
                'password': 'user123',
                'first_name': 'Пользователь',
                'last_name': 'Пользователев',
                'patronymic': 'Пользователевич',
                'role_name': 'user',
            },
            {
                'email': 'guest@example.com',
                'password': 'guest123',
                'first_name': 'Гость',
                'last_name': 'Гостев',
                'patronymic': 'Гостевич',
                'role_name': 'guest',
            },
        ]

        for user_data in test_users:
            role_name = user_data.pop('role_name')
            try:
                role = Role.objects.get(name=role_name)
            except Role.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'Role {role_name} not found, skipping user'))
                continue

            email = user_data['email']
            if User.objects.filter(email=email).exists():
                self.stdout.write(self.style.WARNING(f'User {email} already exists, skipping'))
                continue

            password = user_data.pop('password')
            user = User.objects.create_user(
                password=password,
                role=role,
                **user_data
            )
            self.stdout.write(self.style.SUCCESS(f'Created user: {user.email} with role: {role.name}'))

        self.stdout.write(self.style.SUCCESS('Done seeding users!'))
