import secrets

from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView

from config.settings import EMAIL_HOST_USER
from user.forms import CustomUserCreationForm, UserEditForm
from user.models import User


# Create your views here.
class CustomUserCreationView(CreateView):
    """
    Представление для регистрации нового пользователя.

    Наследуется от Django CreateView и предоставляет функционал:
    - Отображение формы регистрации
    - Создание неактивного пользователя с токеном подтверждения
    - Отправка email с ссылкой для подтверждения регистрации
    - Перенаправление на страницу входа после успешной регистрации
    """

    template_name = "registration.html"
    form_class = CustomUserCreationForm
    success_url = reverse_lazy("user:login")

    def form_valid(self, form):
        """
        Обрабатывает валидную форму регистрации.

        Создает пользователя с неактивным статусом, генерирует уникальный токен
        и отправляет email с ссылкой для подтверждения регистрации.

        Args:
            form (CustomUserCreationForm): Валидная форма регистрации

        Returns:
            HttpResponseRedirect: Редирект на страницу входа

        Raises:
            ValidationError: Если возникла ошибка при отправке email
        """
        user = form.save(commit=False)
        user.is_active = False
        user.token = secrets.token_hex(16)
        user.save()
        address = self.request.get_host()
        url = f"http://{address}/user/valid_token/{user.token}"

        try:
            send_mail(
                subject="Подтвердите email",
                message=f"Перейдите по ссылке {url}",
                from_email=EMAIL_HOST_USER,
                recipient_list=[user.email],
            )

        except Exception:

            raise ValidationError("проверьте данные и повторите позже")

        return super().form_valid(form)


def valid_user_from_email(request, token):
    """
    Функция-представление для подтверждения email пользователя по токену.

    Активирует учетную запись пользователя при переходе по ссылке из email.

    Args:
        request (HttpRequest): Объект HTTP запроса
        token (str): Уникальный токен подтверждения, сгенерированный при регистрации

    Returns:
        HttpResponseRedirect: Перенаправление на страницу входа после активации
        Http404: Если пользователь с указанным токеном не найден
        PermissionDenied: Если произошла ошибка при активации пользователя
    """
    user = get_object_or_404(User, token=token)
    if user:
        user.is_active = True
        user.save()
        return redirect("user:login")

    return PermissionDenied


class UserUpdateView(LoginRequiredMixin, UpdateView):
    """
    Представление для редактирования профиля пользователя.

    Наследуется от Django UpdateView с требованием аутентификации.
    Предоставляет функционал:
    - Редактирование данных пользователя
    - Доступ только для авторизованных пользователей
    - Перенаправление на главную страницу после успешного обновления

    Attributes:
        model (User): Модель пользователя для редактирования
        form_class (UserEditForm): Форма редактирования профиля
        template_name (str): Шаблон для отображения формы
        success_url (str): URL для перенаправления после успешного обновления
    """

    model = User
    form_class = UserEditForm
    template_name = "profile.html"
    success_url = reverse_lazy("main:main")
