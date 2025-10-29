from django import forms

# ✅ Custom widget: multiple upload dəstəyi verir
class MultiFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class UploadForm(forms.Form):
    files = forms.FileField(
        widget=MultiFileInput(attrs={'multiple': True}),
        label="Fayllar (bir neçə fayl seçə bilərsiniz)"
    )
    sheet_name = forms.CharField(required=False, label="Sheet adı (opsional)")


class DateFilterForm(forms.Form):
    date_from = forms.DateField(
        required=False, widget=forms.DateInput(attrs={"type": "date"}), label="Başlama tarixi"
    )
    date_to = forms.DateField(
        required=False, widget=forms.DateInput(attrs={"type": "date"}), label="Bitmə tarixi"
    )
    category = forms.CharField(required=False, label="Kateqoriya")
