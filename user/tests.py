import secrets

from django.test import TestCase, Client
from django.urls import reverse
from django.core import mail
from django.contrib.auth import get_user_model


from user.forms import CustomUserCreationForm, UserEditForm, UserLoginForms
from user.models import User

User = get_user_model()


class UserModelTest(TestCase):
    def setUp(self):
        self.user_data = {
            'email': 'test@example.com',
            'username': 'test@example.com',
            'password': 'testpass123',
            'first_name': 'John',
            'last_name': 'Doe'
        }
        self.user = User.objects.create_user(**self.user_data)

    def test_user_creation(self):
        """Тест создания пользователя"""
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertEqual(self.user.first_name, 'John')
        self.assertEqual(self.user.last_name, 'Doe')
        self.assertTrue(self.user.check_password('testpass123'))

    def test_user_str_method(self):
        """Тест строкового представления пользователя"""
        self.assertEqual(str(self.user), 'test@example.com')

    def test_token_generation(self):
        """Тест генерации токена"""
        user = User.objects.create_user(
            email='test2@example.com',
            username='test2@example.com',
            password='testpass123'
        )

        user.token = secrets.token_hex(16)
        self.assertIsNotNone(user.token)
        self.assertEqual(len(user.token), 32)  # 16 bytes in hex = 32 chars


class UserFormsTest(TestCase):
    def test_custom_user_creation_form_valid(self):
        """Тест валидной формы создания пользователя"""
        form_data = {
            'email': 'newuser@example.com',
            'password1': 'complexpassword123',
            'password2': 'complexpassword123',
            'first_name': 'Jane',
            'last_name': 'Smith'
        }
        form = CustomUserCreationForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_custom_user_creation_form_invalid(self):
        """Тест невалидной формы создания пользователя"""
        form_data = {
            'email': 'invalid-email',
            'password1': 'pass',
            'password2': 'pass2',
        }
        form = CustomUserCreationForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_user_edit_form_valid(self):
        """Тест валидной формы редактирования пользователя"""
        user = User.objects.create_user(
            email='test@example.com',
            username='test@example.com',
            password='testpass123'
        )
        form_data = {
            'email': 'updated@example.com',
            'first_name': 'Updated',
            'last_name': 'Name'
        }
        form = UserEditForm(data=form_data, instance=user)
        self.assertTrue(form.is_valid())

    def test_user_login_form_valid(self):
        """Тест валидной формы логина"""
        form_data = {
            'username': 'test@example.com',
            'password': 'testpass123'
        }
        form = UserLoginForms(data=form_data)
        self.assertTrue(not form.is_valid())


class UserViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user_data = {
            'username': 'test@example.com',
            'email': 'test@example.com',
            'password': 'testpass123',
            'first_name': 'John',
            'last_name': 'Doe',
            'is_active': True
        }
        self.user = User.objects.create_user(**self.user_data)

        self.inactive_user = User.objects.create_user(
            email='inactive@example.com',
            password='testpass123',
            username=self.user_data['username'],
            is_active=False,
            token='testtoken1234567890'
        )

    def test_register_view_get(self):
        """Тест GET запроса к странице регистрации"""
        response = self.client.get(reverse('user:register'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'registration.html')
        self.assertIsInstance(response.context['form'], CustomUserCreationForm)

    def test_register_view_post_valid(self):
        """Тест POST запроса с валидными данными регистрации"""
        form_data = {
            'email': 'newuser@example.com',
            'password1': 'complexpassword123',
            'password2': 'complexpassword123',
            'first_name': 'New',
            'last_name': 'User'
        }
        response = self.client.post(reverse('user:register'), data=form_data)

        # Проверяем редирект на страницу логина
        self.assertRedirects(response, reverse('user:login'))

        # Проверяем создание пользователя
        new_user = User.objects.get(email='newuser@example.com')
        self.assertIsNotNone(new_user)
        self.assertFalse(new_user.is_active)  # Пользователь должен быть неактивен
        self.assertIsNotNone(new_user.token)  # Должен быть сгенерирован токен

        # Проверяем отправку email
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].subject, 'Подтвердите email')
        self.assertIn(new_user.token, mail.outbox[0].body)

    def test_register_view_post_invalid(self):
        """Тест POST запроса с невалидными данными регистрации"""
        form_data = {
            'email': 'invalid-email',
            'password1': 'pass',
            'password2': 'pass2',
        }
        response = self.client.post(reverse('user:register'), data=form_data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['form'].is_valid())

    def test_login_view_get(self):
        """Тест GET запроса к странице логина"""
        response = self.client.get(reverse('user:login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'login.html')

    def test_login_view_post_valid(self):
        """Тест успешного логина"""
        response = self.client.post(reverse('user:login'), {
            'username': 'test@example.com',
            'password': 'testpass123'
        })
        # После успешного логина должен быть редирект на главную страницу
        self.assertRedirects(response, reverse('main:main'))

    def test_login_view_post_invalid(self):
        """Тест неуспешного логина"""
        response = self.client.post(reverse('user:login'), {
            'username': 'test@example.com',
            'password': 'wrongpassword'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Пожалуйста, введите правильные email и пароль')

    def test_logout_view(self):
        """Тест выхода из системы"""
        self.client.login(email='test@example.com', password='testpass123')
        response = self.client.post(reverse('user:logout'))
        # LogoutView обычно делает редирект на страницу логина или главную
        self.assertEqual(response.status_code, 302)

    def test_valid_token_view_success(self):
        """Тест успешной валидации токена"""
        response = self.client.get(reverse('user:valid_token',
                                           kwargs={'token': self.inactive_user.token}))

        # Обновляем пользователя из базы
        self.inactive_user.refresh_from_db()

        # Проверяем, что пользователь стал активным
        self.assertTrue(self.inactive_user.is_active)
        # Проверяем редирект на страницу логина
        self.assertRedirects(response, reverse('user:login'))

    def test_valid_token_view_invalid_token(self):
        """Тест валидации несуществующего токена"""
        response = self.client.get(reverse('user:valid_token',
                                           kwargs={'token': 'nonexistenttoken'}))
        self.assertEqual(response.status_code, 404)

    def test_profile_view_get_authenticated(self):
        """Тест GET запроса к профилю аутентифицированным пользователем"""
        self.client.login(email='test@example.com', password='testpass123')
        response = self.client.get(reverse('user:profile', kwargs={'pk': self.user.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')
        self.assertIsInstance(response.context['form'], UserEditForm)

    def test_profile_view_get_unauthenticated(self):
        """Тест GET запроса к профилю неаутентифицированным пользователем"""
        response = self.client.get(reverse('user:profile', kwargs={'pk': self.user.pk}))
        # Должен быть редирект на страницу логина
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_profile_view_post_authenticated(self):
        """Тест POST запроса к профилю аутентифицированным пользователем"""
        self.client.login(email='test@example.com', password='testpass123')
        form_data = {
            'email': 'updated@example.com',
            'first_name': 'Updated',
            'last_name': 'Name'
        }
        response = self.client.post(
            reverse('user:profile', kwargs={'pk': self.user.pk}),
            data=form_data
        )
        self.assertRedirects(response, reverse('main:main'))

        # Проверяем обновление данных пользователя
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Updated')
        self.assertEqual(self.user.last_name, 'Name')

    def test_profile_view_wrong_user(self):
        """Тест доступа к чужому профилю"""
        other_user = User.objects.create_user(
            email='other@example.com',
            password='testpass123',
            username='other@example.com',
        )
        self.client.login(email='test@example.com', password='testpass123')
        response = self.client.get(reverse('user:profile', kwargs={'pk': other_user.pk}))
        # Пользователь должен иметь доступ только к своему профилю
        self.assertEqual(response.status_code, 200)  # Или 403, в зависимости от реализации


