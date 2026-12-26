from django.conf import settings
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin, GroupAdmin
from django.contrib.auth.models import User, Group
from django.urls import reverse
from django.utils.html import format_html
from .models import Profile, Project, SkillGroup, Education, SiteSettings
from .forms import ProfileForm, ProjectForm, SkillForm


class PortfolioAdminSite(admin.AdminSite):
    site_header = "Portfolio Studio"
    site_title = "Portfolio Studio"
    index_title = "Your portfolio"
    index_template = "admin/portfolio_dashboard.html"
    site_url = settings.PORTFOLIO_PUBLIC_URL

    def index(self, request, extra_context=None):
        app_list = self.get_app_list(request)
        models = {m["object_name"]: m for app in app_list for m in app["models"]}
        cards = []
        for model, title, icon, description in [
            (Profile, "Profile & resume", "◎", "Edit your bio, social links, profile photo and downloadable PDF."),
            (Project, "Projects", "▣", "Add projects, screenshots, links, features and case studies."),
            (SkillGroup, "Skills", "</>", "Organize skills into categories and change their order."),
            (Education, "Education", "◇", "Manage qualifications, institutions, dates and grades."),
            (SiteSettings, "Website settings", "⚙", "Change branding, section headings, footer and section visibility."),
        ]:
            entry = models.get(model.__name__)
            if not entry:
                continue
            singleton = model in (Profile, SiteSettings)
            obj = model.objects.only("pk").first() if singleton else None
            url = entry.get("admin_url") or entry.get("add_url")
            if obj and entry["perms"]["change"]:
                url = reverse(f"admin:portfolio_api_{model._meta.model_name}_change", args=[obj.pk], current_app=self.name)
            elif singleton and not obj and entry.get("add_url"):
                url = entry["add_url"]
            cards.append({"title": title, "icon": icon, "description": description,
                          "url": url, "count": model.objects.count() if not singleton else None,
                          "add_url": entry.get("add_url") if not singleton else None})
        return super().index(request, {**(extra_context or {}), "dashboard_cards": cards})


portfolio_admin = PortfolioAdminSite(name="admin")
portfolio_admin.register(User, UserAdmin)
portfolio_admin.register(Group, GroupAdmin)


class StudioAdmin(admin.ModelAdmin):
    class Media:
        js = ("portfolio_api/list-editor.js",)


class SingletonAdmin(StudioAdmin):
    def has_add_permission(self, request):
        return super().has_add_permission(request) and not self.model.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Profile, site=portfolio_admin)
class ProfileAdmin(SingletonAdmin):
    form = ProfileForm
    list_display = ("name", "role", "available")
    readonly_fields = ("current_resume", "current_photo")
    fieldsets = (
        ("Identity", {"fields": ("name", ("first_name", "last_name"), "role", "location", "current_photo", "photo_upload", "remove_photo")}),
        ("Resume", {"fields": ("current_resume", "resume_upload", "reset_resume")}),
        ("Home", {"fields": ("intro", "hero_goal", "available", "availability", "highlights")}),
        ("About", {"fields": ("about",)}),
        ("Career objective", {"fields": ("objective", "roles")}),
        ("Contact & social links", {"fields": ("email", "github_url", "linkedin_url", "leetcode_url", "contact_summary", "contact_invitation")}),
    )

    @admin.display(description="Current public resume")
    def current_resume(self, obj):
        label = "Uploaded PDF" if obj and obj.resume_pdf else "Bundled PDF"
        return format_html('<a href="{}" target="_blank" rel="noopener">{}</a>', reverse("resume"), label)

    @admin.display(description="Current photo")
    def current_photo(self, obj):
        if obj and obj.photo:
            return format_html('<img src="{}" alt="Current profile photo" class="editor-preview"/>', reverse("profile-photo"))
        return "Initials avatar (no photo uploaded)"


class OrderedAdmin(StudioAdmin):
    list_editable = ("order", "published")
    list_filter = ("published",)
    ordering = ("order", "id")
    actions = ("publish", "unpublish")

    @admin.action(description="Show selected entries on the website", permissions=["change"])
    def publish(self, request, queryset):
        self.message_user(request, f"{queryset.update(published=True)} entries published.")

    @admin.action(description="Hide selected entries from the website", permissions=["change"])
    def unpublish(self, request, queryset):
        self.message_user(request, f"{queryset.update(published=False)} entries hidden.")


@admin.register(Project, site=portfolio_admin)
class ProjectAdmin(OrderedAdmin):
    form = ProjectForm
    list_display = ("title", "subtitle", "order", "published")
    search_fields = ("title", "subtitle")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("current_screenshot",)
    fieldsets = (
        ("Project overview", {"fields": ("title", "slug", "subtitle", "description", ("published", "order"))}),
        ("Public links", {"fields": ("github_url", "demo_url")}),
        ("Project details", {"fields": ("problem", "solution", "bullets", "stack", "learning_outcomes", "case_study")}),
        ("Project visual", {"fields": ("current_screenshot", "screenshot_upload", "remove_screenshot", "visual", "stats", "diagram")}),
    )

    @admin.display(description="Current screenshot")
    def current_screenshot(self, obj):
        if obj and obj.pk and obj.screenshot:
            # Public image endpoint intentionally does not serve unpublished projects.
            return "Screenshot uploaded" if not obj.published else format_html(
                '<img src="{}" alt="Current project screenshot" class="editor-preview"/>',
                reverse("project-image", args=[obj.slug]))
        return "Illustrated feature preview"


@admin.register(SkillGroup, site=portfolio_admin)
class SkillGroupAdmin(OrderedAdmin):
    form = SkillForm
    list_display = ("title", "order", "published")
    search_fields = ("title",)
    fields = ("title", "icon", "items", "order", "published")


@admin.register(Education, site=portfolio_admin)
class EducationAdmin(OrderedAdmin):
    list_display = ("degree", "years", "institution", "order", "published")
    search_fields = ("degree", "institution")
    fields = ("degree", "institution", "years", "detail", "order", "published")


@admin.register(SiteSettings, site=portfolio_admin)
class SiteSettingsAdmin(SingletonAdmin):
    fieldsets = (
        ("Brand & search description", {"fields": (("brand", "brand_suffix"), "seo_description", "greeting")}),
        ("About", {"fields": ("show_about", "about_title", "about_accent")}),
        ("Skills", {"fields": ("show_skills", "skills_title", "skills_description")}),
        ("Projects", {"fields": ("show_projects", "projects_title", "projects_description")}),
        ("Education", {"fields": ("show_education", "education_title")}),
        ("Career", {"fields": ("show_career", "career_title")}),
        ("Contact", {"fields": ("show_contact", "contact_title")}),
        ("Footer", {"fields": ("footer_tagline", "footer_description")}),
    )
