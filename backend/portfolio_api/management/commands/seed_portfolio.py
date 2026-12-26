import json
from pathlib import Path
from django.core.management.base import BaseCommand
from django.db import transaction
from portfolio_api.models import Profile, Project, SkillGroup, Education, SiteSettings

class Command(BaseCommand):
    help = "Load portfolio content from the shared JSON file; preserves edits unless --overwrite is provided."

    def add_arguments(self, parser):
        parser.add_argument("--overwrite", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        data_path = Path(__file__).resolve().parents[4] / "src" / "data" / "portfolio.json"
        data = json.loads(data_path.read_text(encoding="utf8"))
        overwrite = options["overwrite"]
        SiteSettings.objects.get_or_create(pk=1)
        if Profile.objects.exists() and not overwrite:
            self.stdout.write(self.style.SUCCESS("Portfolio already initialized; existing edits and deletions preserved."))
            return
        method = "update_or_create" if overwrite else "get_or_create"
        getattr(Profile.objects, method)(pk=1, defaults=data["profile"])
        for key, model, field in [("projects", Project, "slug"), ("skills", SkillGroup, "title"), ("education", Education, "degree")]:
            for order, item in enumerate(data[key]):
                item = dict(item)
                identity = item.pop(field)
                getattr(model.objects, method)(**{field: identity}, defaults={**item, "order": order})
        self.stdout.write(self.style.SUCCESS("Portfolio data initialized."))
