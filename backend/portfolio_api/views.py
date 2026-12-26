
import re
from html import escape
from django.conf import settings
from django.db.models import Case, When, Value, BooleanField
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_safe
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from .models import Profile, Project, SkillGroup, Education, SiteSettings
from .serializers import ProfileSerializer, ProjectSerializer, SkillSerializer, EducationSerializer, SiteSettingsSerializer


class PortfolioView(APIView):
    """Public read-only content, without the uploaded binary files or hidden entries."""
    permission_classes = [AllowAny]
    http_method_names = ["get", "head", "options"]

    def get(self, request):
        profile = Profile.objects.defer("photo", "resume_pdf").annotate(has_photo=Case(
            When(photo__isnull=False, then=Value(True)), default=Value(False), output_field=BooleanField()
        )).first()
        if profile is None:
            return Response({"detail": "Portfolio content has not been initialized."}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        projects = Project.objects.filter(published=True).defer("screenshot").annotate(has_image=Case(
            When(screenshot__isnull=False, then=Value(True)), default=Value(False), output_field=BooleanField()
        ))
        context = {"request": request}
        response = Response({
            "profile": ProfileSerializer(profile, context=context).data,
            "projects": ProjectSerializer(projects, many=True, context=context).data,
            "skills": SkillSerializer(SkillGroup.objects.filter(published=True), many=True).data,
            "education": EducationSerializer(Education.objects.filter(published=True), many=True).data,
            "site": SiteSettingsSerializer(SiteSettings.objects.first() or SiteSettings()).data,
        })
        response["Cache-Control"] = "no-store"
        return response


def media_response(data, content_type):
    response = HttpResponse(bytes(data), content_type=content_type)
    response["Cache-Control"] = "no-store"
    response["X-Content-Type-Options"] = "nosniff"
    return response


@require_safe
def resume(request):
    profile = Profile.objects.only("resume_pdf").first()
    if profile and profile.resume_pdf:
        response = media_response(profile.resume_pdf, "application/pdf")
        response["Content-Disposition"] = 'attachment; filename="Resume.pdf"'
        return response
    path = settings.FRONTEND_ROOT / "public" / "Vinod-Prajapati-Resume.pdf"
    if not path.is_file():
        raise Http404
    response = FileResponse(path.open("rb"), as_attachment=True, filename="Vinod-Prajapati-Resume.pdf", content_type="application/pdf")
    response["Cache-Control"] = "no-store"
    return response


@require_safe
def profile_photo(request):
    profile = Profile.objects.only("photo").first()
    if not profile or not profile.photo:
        raise Http404
    return media_response(profile.photo, "image/jpeg")


@require_safe
def project_image(request, slug):
    project = get_object_or_404(Project.objects.only("screenshot"), slug=slug, published=True)
    if not project.screenshot:
        raise Http404
    return media_response(project.screenshot, "image/jpeg")


@require_safe
def frontend(request):
    path = settings.FRONTEND_ROOT / "dist" / "index.html"
    if not path.is_file():
        return HttpResponse("Build the frontend first: run npm ci and npm run build in the project root.", status=503)
    html = path.read_text(encoding="utf-8").replace("<html ", '<html data-live-portfolio="true" ', 1)
    profile = Profile.objects.only("name", "role").first()
    site = SiteSettings.objects.only("seo_description").first() or SiteSettings()
    if profile:
        title = escape(f"{profile.name} | {profile.role}")
        html = re.sub(r"<title>.*?</title>", lambda _: f"<title>{title}</title>", html, count=1)
    description = escape(site.seo_description, quote=True)
    html = re.sub(r'<meta name="description" content="[^"]*"\s*/?>',
                  lambda _: f'<meta name="description" content="{description}"/>', html, count=1)
    response = HttpResponse(html, content_type="text/html")
    response["Cache-Control"] = "no-store"
    return response


@require_safe
def frontend_asset(request, filename):
    # Only Vite-generated asset file names are accepted; no arbitrary paths.
    if not re.fullmatch(r"[A-Za-z0-9_.-]+\.(js|css|png|jpg|jpeg|svg|webp|woff2?)", filename):
        raise Http404
    path = settings.FRONTEND_ROOT / "dist" / "assets" / filename
    if not path.is_file():
        raise Http404
    response = FileResponse(path.open("rb"))
    response["Cache-Control"] = "public, max-age=31536000, immutable"
    return response


@require_safe
def favicon(request):
    path = settings.FRONTEND_ROOT / "public" / "favicon.svg"
    return FileResponse(path.open("rb"), content_type="image/svg+xml")
