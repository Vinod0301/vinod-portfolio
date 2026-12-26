from django.db import models

def default_highlights():
    return [
        {"title": "Build", "text": "React.js · HTML · CSS"},
        {"title": "Engineer", "text": "Python · Django · REST APIs"},
        {"title": "Design data", "text": "SQL · MySQL · PostgreSQL"},
    ]


class Profile(models.Model):
    name = models.CharField(max_length=120)
    first_name = models.CharField(max_length=60)
    last_name = models.CharField(max_length=60)
    role = models.CharField(max_length=160)
    intro = models.TextField()
    location = models.CharField(max_length=100)
    available = models.BooleanField(default=True)
    email = models.EmailField()
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    leetcode_url = models.URLField(blank=True)
    about = models.JSONField(default=list, help_text="JSON list of paragraphs.")
    contact_summary = models.TextField()
    hero_goal = models.TextField(blank=True, default="")
    availability = models.JSONField(default=list, blank=True)
    objective = models.TextField(blank=True, default="")
    roles = models.JSONField(default=list, blank=True)
    contact_invitation = models.TextField(blank=True, default="")

    highlights = models.JSONField(default=default_highlights, blank=True)
    photo = models.BinaryField(null=True, blank=True, editable=False)
    resume_pdf = models.BinaryField(null=True, blank=True, editable=False)

    class Meta:
        verbose_name = "Profile & resume"
        verbose_name_plural = "Profile & resume"

    def __str__(self):
        return self.name

class Project(models.Model):
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=100)
    subtitle = models.CharField(max_length=160)
    description = models.TextField()
    problem = models.TextField(blank=True, default="")
    solution = models.TextField(blank=True, default="")
    learning_outcomes = models.TextField(blank=True, default="")
    case_study = models.JSONField(default=list, blank=True)
    bullets = models.JSONField(default=list, blank=True)
    stack = models.JSONField(default=list, blank=True)
    github_url = models.URLField(blank=True)
    demo_url = models.URLField(blank=True)
    visual = models.CharField(max_length=20, choices=[("food", "Facts and diagram"), ("finance", "Feature overview")], default="food")
    screenshot = models.BinaryField(null=True, blank=True, editable=False)
    stats = models.JSONField(default=list, blank=True)
    diagram = models.JSONField(default=list, blank=True)
    published = models.BooleanField(default=True, help_text="Show on the public portfolio.")
    order = models.PositiveIntegerField(default=0, help_text="Lower numbers appear first.")

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

class SkillGroup(models.Model):
    title = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=20)
    items = models.JSONField(default=list)
    published = models.BooleanField(default=True, help_text="Show on the public portfolio.")
    order = models.PositiveIntegerField(default=0, help_text="Lower numbers appear first.")

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

class Education(models.Model):
    years = models.CharField(max_length=40)
    degree = models.CharField(max_length=160, unique=True)
    institution = models.CharField(max_length=160)
    detail = models.CharField(max_length=120, blank=True)
    published = models.BooleanField(default=True, help_text="Show on the public portfolio.")
    order = models.PositiveIntegerField(default=0, help_text="Lower numbers appear first.")

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.degree


class SiteSettings(models.Model):
    brand = models.CharField(max_length=40, default="Vinod")
    brand_suffix = models.CharField(max_length=20, default=".dev", blank=True)
    seo_description = models.TextField(default="Vinod Prajapati — entry-level software developer specializing in Python, Django, React.js and SQL.")
    greeting = models.CharField(max_length=100, default="Hello, World! 👋")
    about_title = models.CharField(max_length=140, default="Turning Ideas Into Digital Solutions")
    about_accent = models.CharField(max_length=140, default="Curiosity meets code.")
    skills_title = models.CharField(max_length=140, default="My Technical Toolkit")
    skills_description = models.TextField(default="Technologies, programming languages, and development tools I use to turn ideas into working applications.", blank=True)
    projects_title = models.CharField(max_length=140, default="From Ideas to Real-World Applications")
    projects_description = models.TextField(default="A collection of projects demonstrating my technical knowledge, creativity, and ability to solve practical problems through software development.", blank=True)
    education_title = models.CharField(max_length=140, default="Academic Background")
    career_title = models.CharField(max_length=140, default="Building a career in software")
    contact_title = models.CharField(max_length=140, default="Let's Build Something Together")
    footer_tagline = models.CharField(max_length=200, default="Software Developer | Problem Solver | Continuous Learner")
    footer_description = models.TextField(default="Passionate about building software that makes everyday life simpler.", blank=True)
    show_about = models.BooleanField(default=True)
    show_skills = models.BooleanField(default=True)
    show_projects = models.BooleanField(default=True)
    show_education = models.BooleanField(default=True)
    show_career = models.BooleanField(default=True)
    show_contact = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Website settings"
        verbose_name_plural = "Website settings"

    def __str__(self):
        return "Website settings"
