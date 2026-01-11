from django.urls import path
from .views import daftar_view, branches_api, category_selection_view, registration_success_view

app_name = "membership"

urlpatterns = [
    path("", category_selection_view, name="daftar_home"),
    path("borang/", daftar_view, name="daftar_form"),
    path("berjaya/", registration_success_view, name="registration_success"),
    path("api/branches/", branches_api, name="branches_api"),

]

