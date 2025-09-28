from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.views.generic import TemplateView, ListView
from packaging.requirements import Requirement

from user.models import ReportFile


# Create your views here.
class MainTemplateView(LoginRequiredMixin, ListView):
    """
    Представление для отображения главной страницы с отчетами пользователя.

    Наследуется от Django ListView и отображает список отчетов,
    принадлежащих текущему аутентифицированному пользователю.

    Attributes:
        template_name (str): Путь к HTML шаблону для отображения
        model (ReportFile): Модель отчетов для отображения
        context_object_name (str): Имя переменной контекста для списка отчетов
    """
    template_name = 'main_page.html'
    model = ReportFile
    context_object_name = 'reports'

    def get_queryset(self):
        """
        Возвращает QuerySet отчетов, отфильтрованных по текущему пользователю.

        Переопределяет метод get_queryset для фильтрации данных по пользователю.
        Показывает только те отчеты, которые принадлежат текущему аутентифицированному пользователю.

        Returns:
            QuerySet: Набор объектов ReportFile, связанных с текущим пользователем
                     и отсортированных в порядке, определенном моделью

        Note:
            Требует аутентификации пользователя. Для неаутентифицированных пользователей
            может вызвать исключение, если не обработано должным образом.
        """
        return ReportFile.objects.filter(user=self.request.user).all()
