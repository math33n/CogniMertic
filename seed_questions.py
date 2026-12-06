from django.core.management.base import BaseCommand
from iqtest.models import IntelligenceCategory, Question
from iqtest.question_bank import CATEGORIES, QUESTIONS


class Command(BaseCommand):
    help = "Seeds PostgreSQL/SQLite with the 9 intelligence categories and 36 IQ questions."

    def handle(self, *args, **options):
        cat_map = {}
        for cat in CATEGORIES:
            obj, _ = IntelligenceCategory.objects.update_or_create(
                slug=cat["slug"],
                defaults={
                    "name": cat["name"],
                    "color": cat["color"],
                    "description": cat["description"],
                },
            )
            cat_map[cat["slug"]] = obj

        for q in QUESTIONS:
            Question.objects.update_or_create(
                code=q["code"],
                defaults={
                    "category": cat_map[q["category"]],
                    "difficulty": q["difficulty"],
                    "prompt": q["prompt"],
                    "options": q["options"],
                    "correct_index": q["correct_index"],
                    "explanation": q["explanation"],
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(CATEGORIES)} categories and {len(QUESTIONS)} questions."
            )
        )
