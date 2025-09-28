from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

from user.models import ReportFile
from main.views import MainTemplateView

User = get_user_model()


class MainURLsTest(TestCase):
    """Тесты для URL-адресов главного приложения"""

    def test_main_url_exists(self):
        """Тест доступности главной страницы"""
        response = self.client.get('/main/')
        self.assertEqual(response.status_code, 302)  # Редирект на логин для неаутентифицированных

    def test_main_url_accessible_by_name(self):
        """Тест доступности главной страницы по имени"""
        response = self.client.get(reverse('main:main'))
        self.assertEqual(response.status_code, 302)  # Редирект на логин для неаутентифицированных

    def test_main_url_uses_correct_app_name(self):
        """Тест корректности имени приложения в URL"""
        self.assertEqual(reverse('main:main'), '/main/')


class MainTemplateViewTest(TestCase):
    """Тесты для представления MainTemplateView"""

    def setUp(self):
        """Настройка тестовых данных"""
        self.client = Client()
        self.user = User.objects.create_user(
            email='test@example.com',
            username='test@example.com',
            password='testpass123'
        )
        self.other_user = User.objects.create_user(
            email='other@example.com',
            username='test@example.com',
            password='testpass123'
        )

        # Создаем отчеты для тестового пользователя
        self.report1 = ReportFile.objects.create(
            name='report1.xlsx',
            user=self.user
        )
        self.report2 = ReportFile.objects.create(
            name='report2.xlsx',
            user=self.user
        )

        # Создаем отчет для другого пользователя
        self.other_report = ReportFile.objects.create(
            name='other_report.xlsx',
            user=self.other_user
        )

    def test_view_uses_correct_template(self):
        """Тест использования корректного шаблона"""
        self.client.login(email='test@example.com', password='testpass123')
        response = self.client.get(reverse('main:main'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'main_page.html')

    def test_view_requires_authentication(self):
        """Тест требования аутентификации для доступа к странице"""
        response = self.client.get(reverse('main:main'))
        self.assertEqual(response.status_code, 302)  # Редирект на страницу логина
        self.assertIn('/login/', response.url)  # Проверяем редирект на логин

    def test_view_context_contains_reports(self):
        """Тест наличия отчетов в контексте"""
        self.client.login(email='test@example.com', password='testpass123')
        response = self.client.get(reverse('main:main'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('reports', response.context)
        self.assertEqual(response.context['reports'].count(), 2)

    def test_get_queryset_returns_only_user_reports(self):
        """Тест, что get_queryset возвращает только отчеты текущего пользователя"""
        self.client.login(email='test@example.com', password='testpass123')

        # Создаем представление и устанавливаем request
        view = MainTemplateView()
        view.request = type('Request', (), {'user': self.user})()

        queryset = view.get_queryset()

        # Проверяем, что возвращаются только отчеты текущего пользователя
        self.assertEqual(queryset.count(), 2)
        self.assertIn(self.report1, queryset)
        self.assertIn(self.report2, queryset)
        self.assertNotIn(self.other_report, queryset)

    def test_reports_ordered_correctly(self):
        """Тест порядка отображения отчетов"""
        self.client.login(email='test@example.com', password='testpass123')
        response = self.client.get(reverse('main:main'))

        reports = list(response.context['reports'])
        # Проверяем порядок (по умолчанию - по возрастанию pk или created_at)
        self.assertEqual(reports[0].name, 'report1.xlsx')
        self.assertEqual(reports[1].name, 'report2.xlsx')

    def test_context_object_name(self):
        """Тест корректности имени переменной контекста"""
        self.client.login(email='test@example.com', password='testpass123')
        response = self.client.get(reverse('main:main'))
        self.assertIn('reports', response.context)

    def test_empty_reports_list(self):
        """Тест отображения пустого списка отчетов"""
        # Создаем нового пользователя без отчетов
        new_user = User.objects.create_user(
            email='new@example.com',
            username='test@example.com',
            password='testpass123'
        )
        self.client.login(email='new@example.com', password='testpass123')

        response = self.client.get(reverse('main:main'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['reports']), 0)

    def test_report_fields_in_context(self):
        """Тест наличия всех полей отчета в контексте"""
        self.client.login(email='test@example.com', password='testpass123')
        response = self.client.get(reverse('main:main'))

        report = response.context['reports'].first()
        self.assertIsNotNone(report)
        self.assertEqual(report.name, 'report1.xlsx')
        self.assertEqual(report.user, self.user)
        self.assertTrue(report.status)  # Проверяем дефолтное значение status

    def test_multiple_users_reports_isolation(self):
        """Тест изоляции отчетов между разными пользователями"""
        # Логинимся под вторым пользователем
        self.client.login(email='other@example.com', password='testpass123')
        response = self.client.get(reverse('main:main'))

        reports = response.context['reports']
        self.assertEqual(reports.count(), 1)
        self.assertEqual(reports.first().name, 'other_report.xlsx')
        self.assertEqual(reports.first().user, self.other_user)


class MainTemplateViewIntegrationTest(TestCase):
    """Интеграционные тесты для главного представления"""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='test@example.com',
            username='test@example.com',
            password='testpass123'
        )

    def test_full_integration_flow(self):
        """Тест полного потока: логин -> главная страница -> проверка контекста"""
        # Логинимся
        login_success = self.client.login(email='test@example.com', password='testpass123')
        self.assertTrue(login_success)

        # Переходим на главную страницу
        response = self.client.get(reverse('main:main'))

        # Проверяем успешность запроса
        self.assertEqual(response.status_code, 200)

        # Проверяем контекст
        self.assertIn('reports', response.context)
        self.assertEqual(response.context['reports'].count(), 0)  # У нового пользователя нет отчетов

    def test_view_inheritance(self):
        """Тест корректности наследования представления"""
        view = MainTemplateView()
        self.assertEqual(view.template_name, 'main_page.html')
        self.assertEqual(view.model, ReportFile)
        self.assertEqual(view.context_object_name, 'reports')


class MainTemplateViewSecurityTest(TestCase):
    """Тесты безопасности главного представления"""

    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(
            email='user1@example.com',
            username='test@example.com',
            password='testpass123'
        )
        self.user2 = User.objects.create_user(
            email='user2@example.com',
            username='test@example.com',
            password='testpass123'
        )

        # Создаем отчет для первого пользователя
        self.user1_report = ReportFile.objects.create(
            name='user1_report.xlsx',
            user=self.user1
        )

    def test_cannot_access_other_user_reports(self):
        """Тест, что пользователь не может видеть отчеты другого пользователя"""
        # Логинимся под вторым пользователем
        self.client.login(email='user2@example.com', password='testpass123')
        response = self.client.get(reverse('main:main'))

        # Проверяем, что в контексте нет отчетов первого пользователя
        reports = response.context['reports']
        self.assertEqual(reports.count(), 0)
        self.assertNotIn(self.user1_report, reports)
