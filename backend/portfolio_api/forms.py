"""Structured admin editors. The stored data remains plain JSON for the API."""
import io
from django import forms
from PIL import Image, ImageOps
from .models import Profile, Project, SkillGroup


class ListWidget(forms.Textarea):
    def __init__(self, columns=None):
        super().__init__(attrs={"class": "portfolio-list-editor", "data-columns": ",".join(columns or []), "rows": 4})


class ListField(forms.JSONField):
    def __init__(self, columns=None, **kwargs):
        self.columns = columns
        super().__init__(widget=ListWidget(columns), required=False, **kwargs)

    def clean(self, value):
        value = super().clean(value)
        if value is None:
            return []
        if not isinstance(value, list) or len(value) > 100:
            raise forms.ValidationError("Enter a list of up to 100 entries.")
        for item in value:
            if self.columns:
                if not isinstance(item, dict) or set(item) != set(self.columns):
                    raise forms.ValidationError("Complete every field in each entry.")
                values = item.values()
            else:
                values = [item]
            if any(not isinstance(v, str) or not v.strip() for v in values):
                raise forms.ValidationError("Each entry must contain text. Delete unused rows.")
        return value


def clean_image(upload):
    if not upload:
        return None
    if upload.size > 5 * 1024 * 1024:
        raise forms.ValidationError("Choose a photo or screenshot under 5 MB.")
    try:
        upload.seek(0)
        with Image.open(upload) as image:
            if image.width * image.height > 20_000_000:
                raise ValueError("Image too large")
            image = ImageOps.exif_transpose(image)
            image.thumbnail((1600, 1600))
            image = image.convert("RGB")
            out = io.BytesIO()
            image.save(out, format="JPEG", quality=90, optimize=True)
            return out.getvalue()
    except (OSError, ValueError, Image.DecompressionBombError):
        raise forms.ValidationError("Choose a supported, valid image under 20 megapixels.")


class ProfileForm(forms.ModelForm):
    about = ListField(label="About paragraphs")
    availability = ListField(label="Availability badges")
    roles = ListField(label="Interested roles")
    highlights = ListField(columns=["title", "text"], label="Hero profile highlights")
    resume_upload = forms.FileField(required=False, label="Upload new resume (PDF)",
        widget=forms.ClearableFileInput(attrs={"accept": "application/pdf,.pdf"}),
        help_text="PDF only, maximum 10 MB. The download button will use this file after saving.")
    reset_resume = forms.BooleanField(required=False, label="Restore the bundled resume")
    photo_upload = forms.ImageField(required=False, label="Upload profile photo",
        widget=forms.ClearableFileInput(attrs={"accept": "image/*"}),
        help_text="Maximum 5 MB. Converted to a web-friendly JPEG.")
    remove_photo = forms.BooleanField(required=False, label="Remove uploaded photo")

    class Meta:
        model = Profile
        exclude = []

    def clean_resume_upload(self):
        upload = self.cleaned_data["resume_upload"]
        if upload:
            if upload.size > 10 * 1024 * 1024 or upload.read(5) != b"%PDF-":
                raise forms.ValidationError("Choose a valid PDF under 10 MB.")
            upload.seek(0)
            return upload.read()
        return None

    def clean_photo_upload(self):
        return clean_image(self.cleaned_data["photo_upload"])

    def clean(self):
        data = super().clean()
        if data.get("resume_upload") and data.get("reset_resume"):
            self.add_error("reset_resume", "Choose either upload or restore.")
        if data.get("photo_upload") and data.get("remove_photo"):
            self.add_error("remove_photo", "Choose either upload or remove.")
        return data

    def save(self, commit=True):
        obj = super().save(commit=False)
        if self.cleaned_data["reset_resume"]:
            obj.resume_pdf = None
        elif self.cleaned_data["resume_upload"]:
            obj.resume_pdf = self.cleaned_data["resume_upload"]
        if self.cleaned_data["remove_photo"]:
            obj.photo = None
        elif self.cleaned_data["photo_upload"]:
            obj.photo = self.cleaned_data["photo_upload"]
        if commit:
            obj.save()
        return obj


class ProjectForm(forms.ModelForm):
    bullets = ListField(label="Key features")
    stack = ListField(label="Technology stack")
    diagram = ListField(label="Diagram steps / feature tiles")
    stats = ListField(columns=["value", "label"], label="Visual statistics")
    case_study = ListField(columns=["title", "text"], label="Case study sections")
    screenshot_upload = forms.ImageField(required=False, label="Upload project screenshot",
        widget=forms.ClearableFileInput(attrs={"accept": "image/*"}),
        help_text="Optional, maximum 5 MB. Replaces the illustrated feature preview.")
    remove_screenshot = forms.BooleanField(required=False, label="Remove uploaded screenshot")

    class Meta:
        model = Project
        exclude = []

    def clean_screenshot_upload(self):
        return clean_image(self.cleaned_data["screenshot_upload"])

    def clean(self):
        data = super().clean()
        if data.get("screenshot_upload") and data.get("remove_screenshot"):
            self.add_error("remove_screenshot", "Choose either upload or remove.")
        return data

    def save(self, commit=True):
        obj = super().save(commit=False)
        if self.cleaned_data["remove_screenshot"]:
            obj.screenshot = None
        elif self.cleaned_data["screenshot_upload"]:
            obj.screenshot = self.cleaned_data["screenshot_upload"]
        if commit:
            obj.save()
        return obj


class SkillForm(forms.ModelForm):
    items = ListField(label="Skills")

    class Meta:
        model = SkillGroup
        fields = "__all__"
