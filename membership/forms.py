from django import forms
from django.forms import inlineformset_factory
from django.forms.widgets import SelectDateWidget
from django.core.validators import RegexValidator
import datetime

from .models import Application, ApplicantChild, Branch

# Malay month names for SelectDateWidget
MONTHS_MS = {
    1: "Januari",
    2: "Februari",
    3: "Mac",
    4: "April",
    5: "Mei",
    6: "Jun",
    7: "Julai",
    8: "Ogos",
    9: "September",
    10: "Oktober",
    11: "November",
    12: "Disember",
}


class MemberApplicationForm(forms.ModelForm):

    # IC split into 3 fields
    ic_part1 = forms.CharField(max_length=6, label="No. KP (Baru)", required=True)
    ic_part2 = forms.CharField(max_length=2, required=True)
    ic_part3 = forms.CharField(max_length=4, required=True)

    # Proxy IC split into 3 fields (optional)
    proxy_ic_part1 = forms.CharField(max_length=6, required=False)
    proxy_ic_part2 = forms.CharField(max_length=2, required=False)
    proxy_ic_part3 = forms.CharField(max_length=4, required=False)

    # Date dropdown
    birth_date = forms.DateField(
        required=False,
        widget=SelectDateWidget(
            years=range(1950, datetime.date.today().year + 1),
            months=MONTHS_MS,
            empty_label=("Tahun", "Bulan", "Hari"),
        ),
        label="Tarikh Lahir",
    )

    proxy_birth_date = forms.DateField(
        required=False,
        widget=SelectDateWidget(
            years=range(1950, datetime.date.today().year + 1),
            months=MONTHS_MS,
            empty_label=("Tahun", "Bulan", "Hari"),
        ),
        label="Tarikh Lahir Proksi",
    )

    # Consent checkbox (required)
    consent = forms.BooleanField(
        required=True,
        label="Saya bersetuju dan mengesahkan",
        error_messages={
            "required": "Sila sahkan persetujuan sebelum menghantar permohonan."
        },
    )

    # ========== INIT ==============
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Apply Bootstrap styling globally
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({"class": "form-check-input"})
                continue
            # Use form-select for dropdowns, form-control for text inputs
            if isinstance(field.widget, (forms.Select, forms.SelectMultiple)):
                field.widget.attrs.update({"class": "form-select form-select-sm"})
            else:
                field.widget.attrs.update({"class": "form-control form-control-sm"})

       

        # IC 3-part styling
        for name in ["ic_part1", "ic_part2", "ic_part3"]:
            self.fields[name].widget.attrs.update({
                "class": "form-control form-control-sm",
                "inputmode": "numeric",
                "pattern": "[0-9]*",
            })
        for name in ["proxy_ic_part1", "proxy_ic_part2", "proxy_ic_part3"]:
            self.fields[name].widget.attrs.update({
                "class": "form-control form-control-sm",
                "inputmode": "numeric",
                "pattern": "[0-9]*",
            })

        # Phone validation and styling
        phone_validator = RegexValidator(
            regex=r'^\+\d+$',
            message="Format mestilah mempunyai kod negara dan tiada sengkang (contoh: +60123456789)."
        )
        phone_fields = [
            'phone_mobile', 'phone_home', 'phone_office',
            'proxy_phone', 'proxy_phone_home', 'proxy_phone_office'
        ]
        for name in phone_fields:
            if name in self.fields:
                self.fields[name].validators.append(phone_validator)

        # Hide raw proxy_ic model field (we'll combine parts in clean)
        if "proxy_ic" in self.fields:
            self.fields["proxy_ic"].widget = forms.HiddenInput()

        # Ensure SelectDateWidget gets Bootstrap styling via widget attrs
        if isinstance(self.fields.get("birth_date").widget, SelectDateWidget):
            self.fields["birth_date"].widget.attrs.update({
                "class": "form-select form-select-sm"
            })
        
        if isinstance(self.fields.get("proxy_birth_date").widget, SelectDateWidget):
            self.fields["proxy_birth_date"].widget.attrs.update({
                "class": "form-select form-select-sm"
            })

        # Turn branch_name into a dependent dropdown populated via JS
        self.fields["branch_name"].widget = forms.Select(choices=[("", "Pilih nama cawangan")])
        self.fields["branch_name"].widget.attrs.update({
            "class": "form-select form-select-sm",
            "data-placeholder": "Pilih nama cawangan",
        })
        # Ensure branch_type is a select populated from existing Branch.jenis_cawangan
        jenis_list = list(Branch.objects.order_by().values_list("jenis_cawangan", flat=True).distinct())
        jenis_choices = [("", "Pilih jenis cawangan")] + [(j, j) for j in jenis_list]
        self.fields["branch_type"].widget = forms.Select(choices=jenis_choices)
        self.fields["branch_type"].widget.attrs.update({
            "class": "form-select form-select-sm"
        })

    # ========== CLEAN METHOD ==========
    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get("ic_part1")
        p2 = cleaned.get("ic_part2")
        p3 = cleaned.get("ic_part3")

        # Combine into model field ic_no
        if p1 and p2 and p3:
            cleaned["ic_no"] = f"{p1}-{p2}-{p3}"

        # Combine proxy IC parts into model field proxy_ic (optional)
        pp1 = cleaned.get("proxy_ic_part1")
        pp2 = cleaned.get("proxy_ic_part2")
        pp3 = cleaned.get("proxy_ic_part3")
        if pp1 and pp2 and pp3:
            cleaned["proxy_ic"] = f"{pp1}-{pp2}-{pp3}"

        return cleaned

    # ========== SAVE OVERRIDE ==========
    def save(self, commit=True):
        """
        Ensure the combined IC gets persisted to the model field `ic_no`.
        Using ModelForm.save(commit=False) so we can set `ic_no` which is not
        part of Meta.fields (the form uses ic_part1/2/3 inputs instead).
        """
        instance = super().save(commit=False)

        p1 = self.cleaned_data.get("ic_part1")
        p2 = self.cleaned_data.get("ic_part2")
        p3 = self.cleaned_data.get("ic_part3")
        if p1 and p2 and p3:
            instance.ic_no = f"{p1}-{p2}-{p3}"

        # proxy_ic is included in Meta.fields and set via clean(),
        # so no extra handling is required here.

        # Derive branch_code from selected branch_name + branch_type
        jenis = self.cleaned_data.get("branch_type")
        nama = self.cleaned_data.get("branch_name")
        if jenis and nama:
            try:
                br = Branch.objects.get(jenis_cawangan=jenis, nama_cawangan=nama)
                instance.branch_code = br.kod_cawangan
            except Branch.DoesNotExist:
                # leave branch_code empty if not found
                pass

        if commit:
            instance.save()
        return instance

    # ========== META ==========
    class Meta:
        model = Application
        fields = [
            "category",
            "branch_type",
            "branch_name",
            "full_name",
            # "ic_no",  <-- Removed because we handle it manually via ic_part1/2/3
            "relationship_with_student",
            "gender",
            "marital_status",
            "birth_date",
            "state_of_birth",
            "race",
            "address_line1",
            "address_line2",
            "postcode",
            "city",
            "state",
            "occupation_status",
            "phone_mobile",
            "email",
            "phone_home",
            "phone_office",
            # Proxy
            "has_proxy",
            "proxy_name",
            # "proxy_ic", <-- Also ensure this is removed if present (it was hidden, but better to remove from fields if handled manually)
            "proxy_relationship",
            "proxy_birth_date",
            "proxy_gender",
            "proxy_race",
            "proxy_address_line1",
            "proxy_address_line2",
            "proxy_postcode",
            "proxy_city",
            "proxy_state",
            "proxy_occupation_status",
            "proxy_phone",
            "proxy_email",
            "proxy_phone_home",
            "proxy_phone_office",
            "consent",
        ]
        # We can also explicitly exclude it to be safe
        exclude = ["ic_no", "proxy_ic"]

        labels = {
            "branch_type": "Cawangan",
            "branch_name": "Nama MRSM / KM / KPM",
            "full_name": "Nama Pemohon",
            "gender": "Jantina",
            "marital_status": "Status",
            "race": "Bangsa",
            "address_line1": "Alamat 1",
            "address_line2": "Alamat 2",
            "postcode": "Poskod",
            "city": "Bandar",
            "state": "Negeri",
            "occupation_status": "Status Pekerjaan",
            "phone_home": "Tel. Rumah",
            "phone_office": "Tel. Pejabat",
            "phone_mobile": "H/P",
            "has_proxy": "Ada Proksi?",
            "proxy_name": "Nama Proksi",
            "proxy_relationship": "Hubungan dengan Pelajar",
            "proxy_birth_date": "Tarikh Lahir Proksi",
            "proxy_gender": "Jantina Proksi",
            "proxy_race": "Bangsa Proksi",
            "proxy_phone": "H/P Proksi",
            "proxy_email": "Emel Proksi",
            "proxy_phone_home": "Tel. Rumah Proksi",
            "proxy_occupation_status": "Status Pekerjaan Proksi",
            "proxy_phone_office": "Tel. Pejabat Proksi",
        }

        widgets = {
            "category": forms.HiddenInput(),
            "address_line1": forms.TextInput(attrs={"class": "form-control", "placeholder": "Baris 1"}),
            "address_line2": forms.TextInput(attrs={"class": "form-control", "placeholder": "Baris 2 (Optional)"}),
            "postcode": forms.TextInput(attrs={"class": "form-control", "placeholder": "Poskod"}),
            "city": forms.TextInput(attrs={"class": "form-control", "placeholder": "Bandar"}),
            "state": forms.Select(attrs={"class": "form-select"}),
            "proxy_address_line1": forms.TextInput(attrs={"class": "form-control", "placeholder": "Baris 1"}),
            "proxy_address_line2": forms.TextInput(attrs={"class": "form-control", "placeholder": "Baris 2 (Optional)"}),
            "proxy_postcode": forms.TextInput(attrs={"class": "form-control", "placeholder": "Poskod"}),
            "proxy_city": forms.TextInput(attrs={"class": "form-control", "placeholder": "Bandar"}),
            "proxy_state": forms.Select(attrs={"class": "form-select"}),
        }


# ========== CHILD FORM ==========

class ChildForm(forms.ModelForm):
    # Replicate branch_type choices for child
    child_branch_type = forms.ChoiceField(
        choices=[('', 'Pilih Jenis')],
        widget=forms.Select(attrs={'class': 'form-select form-select-sm child-branch-type'})
    )
    
    # We'll use a Select for branch name, but it starts empty/placeholder
    child_branch_name = forms.CharField(
        widget=forms.Select(attrs={'class': 'form-select form-select-sm child-branch-name'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        try:
            jenis_list = list(Branch.objects.order_by().values_list("jenis_cawangan", flat=True).distinct())
            # Ensure no duplicates and sort (though distinct handles duplicates, sorting is good)
            jenis_list = sorted([j for j in jenis_list if j])
            jenis_choices = [("", "Pilih Jenis")] + [(j, j) for j in jenis_list]
            self.fields["child_branch_type"].choices = jenis_choices
        except Exception:
            # If DB table doesn't exist yet
            pass

    class Meta:
        model = ApplicantChild
        fields = ["name", "child_branch_type", "child_branch_name", "child_maktab_no", "level"]

        labels = {
            "name": "Nama Anak",
            "child_branch_type": "Jenis Cawangan",
            "child_branch_name": "Nama Cawangan",
            "child_maktab_no": "No. Maktab",
            "level": "Tingkatan / Tahun",
        }

        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control form-control-sm"}),
            "child_maktab_no": forms.TextInput(attrs={"class": "form-control form-control-sm"}),
            "level": forms.TextInput(attrs={"class": "form-control form-control-sm"}),
        }


ChildFormSet = inlineformset_factory(
    Application,
    ApplicantChild,
    form=ChildForm,
    extra=1,
    can_delete=True,
)








