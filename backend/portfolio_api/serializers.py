from django.urls import reverse
from rest_framework import serializers
from .models import Profile, Project, SkillGroup, Education, SiteSettings


class ProfileSerializer(serializers.ModelSerializer):
    resume_url = serializers.SerializerMethodField()
    photo_url = serializers.SerializerMethodField()

    def get_resume_url(self, obj):
        return self.context["request"].build_absolute_uri(reverse("resume"))

    def get_photo_url(self, obj):
        return self.context["request"].build_absolute_uri(reverse("profile-photo")) if obj.has_photo else ""

    class Meta:
        model = Profile
        fields = ("name", "first_name", "last_name", "role", "intro", "location", "available", "email",
                  "github_url", "linkedin_url", "leetcode_url", "about", "contact_summary", "hero_goal",
                  "availability", "objective", "roles", "contact_invitation", "highlights", "resume_url", "photo_url")


class ProjectSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    def get_image_url(self, obj):
        return self.context["request"].build_absolute_uri(reverse("project-image", args=[obj.slug])) if obj.has_image else ""

    class Meta:
        model = Project
        fields = ("slug", "title", "subtitle", "description", "bullets", "stack", "github_url",
                  "demo_url", "visual", "stats", "diagram", "problem", "solution", "learning_outcomes",
                  "case_study", "image_url")


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillGroup
        fields = ("title", "icon", "items")


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Education
        fields = ("years", "degree", "institution", "detail")


class SiteSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSettings
        exclude = ("id",)
