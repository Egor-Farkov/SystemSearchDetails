from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.views.generic import ListView

from search_details.models import Detail
from search_details.services import parse_excel
from user.models import ReportFile


# Create your views here.
class SearchTemplateView(ListView):
    """
    Представление для отображения главной страницы поиска деталей.

    Наследуется от Django ListView и отображает список деталей,
    принадлежащих текущему пользователю.

    Attributes:
        template_name (str): Путь к HTML шаблону
        model (Detail): Модель детали для отображения
    """

    template_name = "search_detail_main.html"
    model = Detail

    def get_context_data(self, **kwargs):
        """
        Добавляет в контекст шаблона список деталей текущего пользователя.

        Args:
            **kwargs: Дополнительные аргументы контекста

        Returns:
            dict: Контекст данных для шаблона, содержащий:
                - all_details: QuerySet деталей текущего пользователя
        """
        context = super().get_context_data(**kwargs)
        context["all_details"] = Detail.objects.filter(user=self.request.user).all()
        return context


@require_http_methods(["POST"])
def upload_excel_action(request):
    """
    Обработчик загрузки Excel файла с деталями.

    Обрабатывает POST запрос с загруженным Excel файлом, парсит его содержимое
    и создает записи в базе данных. Предварительно очищает старые данные пользователя.

    Args:
        request (HttpRequest): Объект HTTP запроса, содержащий файл в request.FILES

    Returns:
        HttpResponseRedirect: Перенаправление на страницу поиска деталей

    Flow:
        1. Проверяет наличие файла в запросе
        2. Валидирует расширение файла
        3. Деактивирует старые отчеты и удаляет старые детали пользователя
        4. Парсит Excel файл и создает новые записи деталей
        5. Создает новую запись отчета
        6. В случае ошибки отображает сообщение об ошибке
    """
    try:
        # Проверяем наличие файла
        if "excel_file" not in request.FILES:
            messages.error(request, "Файл не выбран")
            return redirect(reverse("search_details:search"))

        excel_file = request.FILES["excel_file"]

        # Валидация расширения файла
        if not excel_file.name.endswith((".xlsx", ".xls", "xlsm")):
            messages.error(request, "Разрешены только файлы Excel (.xlsx, .xls, .xlsm)")
            return redirect(reverse("search_details:search"))

        # Деактивируем старые отчеты и удаляем старые детали пользователя
        ReportFile.objects.filter(user=request.user).all().update(status=False)
        Detail.objects.filter(user=request.user).delete()

        # Итерация через генератор с фильтрацией
        for record in parse_excel(excel_file):
            sklad = record["sklad"] if isinstance(record["sklad"], str) else ""
            name_detail = record["name_detail"]
            count = record["count"]
            company = record["company"] if isinstance(record["company"], str) else ""
            details = record["details"] if isinstance(record["details"], str) else ""

            # Создаем запись только если name_detail является числом
            if not isinstance(name_detail, int):
                Detail.objects.create(
                    sklad=sklad,
                    name_detail=name_detail,
                    count=count,
                    company=company,
                    details=details,
                    user=request.user,
                )

        # Создаем запись о новом отчете
        ReportFile.objects.create(name=excel_file.name, user=request.user)

    except Exception as e:
        messages.error(request, f"Ошибка загрузки: {str(e)}")

    return redirect(reverse("search_details:search"))
