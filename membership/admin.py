from django.contrib import admin
from .models import Application, ApplicantChild, Branch


class ApplicantChildInline(admin.TabularInline):
    model = ApplicantChild
    extra = 0
    fields = ("name", "school_code", "level")
    show_change_link = True


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("full_name", "ic_no", "branch_type", "branch_name", "created_at")
    search_fields = ("full_name", "ic_no", "branch_type", "branch_name")
    list_filter = ("branch_type", "gender", "marital_status")
    inlines = [ApplicantChildInline]

@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ("kod_cawangan", "jenis_cawangan", "nama_cawangan")
    search_fields = ("kod_cawangan", "jenis_cawangan", "nama_cawangan")
    list_filter = ("jenis_cawangan",)
