from django.urls import path

from search_details.apps import SearchDetailsConfig
from search_details.views import SearchTemplateView, upload_excel_action

app_name = SearchDetailsConfig.name

urlpatterns = [
    path("search_detail_main/", SearchTemplateView.as_view(), name="search"),
    path("upload_excel/", upload_excel_action, name="upload"),
]
