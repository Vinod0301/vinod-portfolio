import pytest
from django.core.management import call_command
from rest_framework.test import APIClient
from .models import Profile, Project

@pytest.mark.django_db
def test_seed_and_public_read_only_api():
    call_command("seed_portfolio")
    client = APIClient()
    response = client.get("/api/portfolio/")
    assert response.status_code == 200
    data = response.json()
    assert data["profile"]["name"] == "Vinod Prajapati"
    assert [p["slug"] for p in data["projects"]] == ["tiffin", "pennywise"]
    assert data["projects"][0]["github_url"] == "https://github.com/Vinod0301/tiffin-food-delivery"
    assert data["projects"][1]["demo_url"] == "https://pennywise-expense-tracker-sable.vercel.app/"
    assert len(data["skills"]) == 8
    assert data["projects"][0]["title"] == "TiffinConnect"
    assert data["projects"][1]["title"] == "ExpenseFlow"
    assert len(data["projects"][1]["case_study"]) == 4
    assert len(data["profile"]["roles"]) == 8
    assert client.post("/api/portfolio/", {}, format="json").status_code == 405

@pytest.mark.django_db
def test_seed_preserves_admin_edit():
    call_command("seed_portfolio")
    Profile.objects.filter(pk=1).update(role="Edited in admin")
    call_command("seed_portfolio")
    assert Profile.objects.get(pk=1).role == "Edited in admin"
    assert Project.objects.count() == 2
    call_command("seed_portfolio", overwrite=True)
    assert Profile.objects.get(pk=1).role != "Edited in admin"

@pytest.mark.django_db
def test_uninitialized_api_is_graceful():
    assert APIClient().get("/api/portfolio/").status_code == 503


import io
import json
from pathlib import Path
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse
from PIL import Image
from .models import SiteSettings, SkillGroup, Education
from .forms import ProfileForm, ProjectForm


def image_upload():
    image = io.BytesIO()
    Image.new("RGB", (50, 50), "blue").save(image, format="PNG")
    return SimpleUploadedFile("picture.png", image.getvalue(), content_type="image/png")


def form_payload(form):
    payload = {}
    for name, field in form.fields.items():
        value = form[name].value()
        if isinstance(value, (list, dict)):
            value = json.dumps(value)
        if value is not None:
            payload[name] = value
    return payload


@pytest.fixture
def owner_client():
    user = get_user_model().objects.create_superuser("vinod-test", "test@example.com", "test-password-only-9!")
    client = Client()
    client.force_login(user)
    return client


@pytest.mark.django_db
def test_admin_login_and_dashboard(owner_client):
    call_command("seed_portfolio")
    assert Client().get("/admin/").status_code == 302
    assert "/admin/login/" in Client().get("/admin/").url
    regular_user = get_user_model().objects.create_user("visitor", password="password")
    regular_client = Client()
    regular_client.force_login(regular_user)
    assert regular_client.get("/admin/").status_code == 302
    page = owner_client.get("/admin/")
    assert page.status_code == 200
    assert b"Manage content" in page.content
    assert b"Profile &amp; resume" in page.content
    profile_page = owner_client.get("/admin/portfolio_api/profile/1/change/")
    assert profile_page.status_code == 200
    assert b"portfolio-list-editor" in profile_page.content
    assert b"resume_upload" in profile_page.content


@pytest.mark.django_db
def test_edit_profile_and_upload_resume_photo(owner_client):
    call_command("seed_portfolio")
    obj = Profile.objects.get()
    data = form_payload(ProfileForm(instance=obj))
    bundled_pdf = (Path(__file__).resolve().parents[2] / "public/Vinod-Prajapati-Resume.pdf").read_bytes()
    data.update(role="Full Stack Developer", about=json.dumps(["Edited about"]),
                resume_upload=SimpleUploadedFile("resume.pdf", bundled_pdf, content_type="application/pdf"),
                photo_upload=image_upload(), _save="Save")
    url = reverse("admin:portfolio_api_profile_change", args=[obj.pk])
    response = owner_client.post(url, data)
    assert response.status_code == 302, response.context["adminform"].form.errors if response.context else ""
    profile = APIClient().get("/api/portfolio/").json()["profile"]
    assert profile["role"] == "Full Stack Developer"
    assert profile["about"] == ["Edited about"]
    assert profile["photo_url"].endswith("/media/profile-photo/")
    resume = Client().get("/media/resume/")
    assert resume.status_code == 200 and resume.content == bundled_pdf
    assert "attachment" in resume["Content-Disposition"]
    assert Client().get("/media/profile-photo/")["Content-Type"] == "image/jpeg"
    assert "resume_pdf" not in profile
    obj.refresh_from_db()
    assert obj.photo
    data = form_payload(ProfileForm(instance=obj))
    data.update(reset_resume="on", remove_photo="on", _save="Save")
    assert owner_client.post(url, data).status_code == 302
    assert Client().get("/media/profile-photo/").status_code == 404
    assert Client().get("/media/resume/").status_code == 200


@pytest.mark.django_db
def test_project_crud_site_settings_and_seed_preserves_deleted(owner_client):
    call_command("seed_portfolio")
    data = dict(title="New project", slug="new-project", subtitle="New subtitle", description="My project",
                bullets='["Feature"]', stack='["Python"]', diagram='["Step"]', stats='[]',
                case_study='[{"title":"Challenge","text":"Example"}]', visual="finance",
                screenshot_upload=image_upload(), order=0, published="on", _save="Save")
    response = owner_client.post(reverse("admin:portfolio_api_project_add"), data)
    assert response.status_code == 302, response.context["adminform"].form.errors if response.context else ""
    project = Project.objects.get(slug="new-project")
    api = APIClient()
    assert any(p["slug"] == project.slug and p["image_url"] for p in api.get("/api/portfolio/").json()["projects"])
    assert Client().get("/media/project/new-project/").status_code == 200
    data = form_payload(ProjectForm(instance=project))
    data.pop("published", None)
    data["_save"] = "Save"
    response = owner_client.post(reverse("admin:portfolio_api_project_change", args=[project.pk]), data)
    assert response.status_code == 302
    assert Client().get("/media/project/new-project/").status_code == 404
    assert not any(p["slug"] == project.slug for p in api.get("/api/portfolio/").json()["projects"])
    # The same generic ordered forms support CRUD for skills and education.
    assert owner_client.post(reverse("admin:portfolio_api_skillgroup_add"), {
        "title":"New skill group","icon":"X","items":'["New skill"]',"order":1,"published":"on","_save":"Save"
    }).status_code == 302
    assert owner_client.post(reverse("admin:portfolio_api_education_add"), {
        "degree":"New degree","institution":"New college","years":"2026","detail":"Grade","order":1,"published":"on","_save":"Save"
    }).status_code == 302
    assert any(s["title"] == "New skill group" for s in api.get("/api/portfolio/").json()["skills"])
    assert any(e["degree"] == "New degree" for e in api.get("/api/portfolio/").json()["education"])
    settings = SiteSettings.objects.get()
    url = reverse("admin:portfolio_api_sitesettings_change", args=[settings.pk])
    page = owner_client.get(url)
    payload = form_payload(page.context["adminform"].form)
    payload.update(brand="Vinax", _save="Save")
    payload.pop("show_skills")
    assert owner_client.post(url, payload).status_code == 302
    assert api.get("/api/portfolio/").json()["site"]["show_skills"] is False
    assert api.get("/api/portfolio/").json()["site"]["brand"] == "Vinax"
    Project.objects.get(slug="tiffin").delete()
    call_command("seed_portfolio")
    assert not Project.objects.filter(slug="tiffin").exists()


@pytest.mark.django_db
def test_reject_invalid_resume_and_list(owner_client):
    call_command("seed_portfolio")
    data = form_payload(ProfileForm(instance=Profile.objects.get()))
    data.update(resume_upload=SimpleUploadedFile("bad.pdf", b"not a PDF"), about='{"unexpected":"object"}', _save="Save")
    response = owner_client.post(reverse("admin:portfolio_api_profile_change", args=[1]), data)
    assert response.status_code == 200
    errors = response.context["adminform"].form.errors
    assert "resume_upload" in errors and "about" in errors
    assert Profile.objects.get().resume_pdf is None


@pytest.mark.django_db
def test_same_origin_build():
    call_command("seed_portfolio")
    response = Client().get("/")
    assert response.status_code == 200
    assert b'data-live-portfolio="true"' in response.content
    assert b"Vinod Prajapati | Software Developer" in response.content
    assert Client().get("/assets/../index.html").status_code == 404
