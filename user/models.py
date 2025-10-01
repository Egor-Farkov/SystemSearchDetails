from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import CASCADE


# Create your models here.
class User(AbstractUser):
    """
    Кастомная модель пользователя, расширяющая стандартную AbstractUser.

    Заменяет стандартное поле username на email в качестве основного идентификатора.
    Добавляет функционал для подтверждения email через токен.

    Attributes:
        username (CharField): Имя пользователя (необязательное поле)
        email (EmailField): Email пользователя, используется как уникальный идентификатор
        token (CharField): Токен для подтверждения email и других операций
    """

    username = models.CharField(max_length=100, null=True, blank=True)
    email = models.EmailField(unique=True)
    token = models.CharField(max_length=100, null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        """
        Метаданные модели пользователя.

        Attributes:
            verbose_name (str): Человекочитаемое имя модели в единственном числе
            verbose_name_plural (str): Человекочитаемое имя модели во множественном числе
        """

        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        """
        Строковое представление объекта пользователя.

        Returns:
            str: Email пользователя
        """
        return self.email


class ReportFile(models.Model):
    """
    Модель для хранения информации об отчетных файлах пользователей.

    Содержит метаданные о загружаемых пользователями отчетах:
    - Время создания
    - Статус активности
    - Связь с пользователем
    - Название отчета

    Attributes:
        created_at (DateTimeField): Дата и время создания записи (автоматически обновляется)
        status (BooleanField): Статус активности отчета (по умолчанию True)
        user (ForeignKey): Ссылка на пользователя, которому принадлежит отчет
        name (CharField): Название отчета
    """

    created_at = models.DateTimeField(auto_now=True)
    status = models.BooleanField(default=True)
    user = models.ForeignKey(User, on_delete=CASCADE)
    name = models.CharField(max_length=300)

    class Meta:
        """
        Метаданные модели отчета.

        Attributes:
            verbose_name (str): Человекочитаемое имя модели в единственном числе
            verbose_name_plural (str): Человекочитаемое имя модели во множественном числе
        """

        verbose_name = "Отчёт"
        verbose_name_plural = "Отчёты"

    def __str__(self):
        """
        Строковое представление объекта отчета.

        Returns:
            str: Название отчета
        """
        return self.name
