from django.db import models
from django.db.models import ForeignKey

from user.models import User


# Create your models here.
class Detail(models.Model):
    """
    Модель для хранения информации о деталях/запчастях.

    Содержит данные о деталях, связанные с конкретным пользователем.
    Используется для хранения информации, полученной из загружаемых Excel файлов.

    Attributes:
        user (ForeignKey): Связь с пользователем, которому принадлежит деталь
        sklad (TextField): Наименование или код склада хранения детали
        name_detail (CharField): Наименование детали/запчасти
        count (PositiveIntegerField): Количество деталей на складе
        company (CharField): Наименование компании-производителя или владельца
        details (CharField): Дополнительная информация или описание детали
    """

    user = ForeignKey(User, on_delete=models.CASCADE)
    sklad = models.TextField(blank=True, null=True)
    name_detail = models.CharField(max_length=100, blank=True, null=True)
    count = models.PositiveIntegerField(blank=True, null=True)
    company = models.CharField(max_length=100, blank=True, null=True)
    details = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        """
        Метаданные модели детали.

        Attributes:
            verbose_name (str): Человекочитаемое имя модели в единственном числе
            verbose_name_plural (str): Человекочитаемое имя модели во множественном числе
        """

        verbose_name = "Деталь"
        verbose_name_plural = "Детали"

    def __str__(self):
        """
        Строковое представление объекта детали.

        Returns:
            str: Дополнительная информация о детали (поле details)
                  или пустая строка, если details не заполнено
        """
        return self.details
