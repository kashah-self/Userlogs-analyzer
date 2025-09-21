from django.urls import path
from . import views
from .views import UserListView

urlpatterns = [
    path("import-excel/", views.import_excel, name="import_excel"),
    path("export-excel/", views.export_excel, name="export_excel"),
    path("users/", UserListView.as_view(), name="user-list")
]
