from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="IntelligenceCategory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("slug", models.SlugField(max_length=40, unique=True)),
                ("name", models.CharField(max_length=60)),
                ("color", models.CharField(default="#4f46e5", max_length=16)),
                ("description", models.TextField(blank=True)),
            ],
            options={
                "verbose_name_plural": "Intelligence Categories",
                "ordering": ["id"],
            },
        ),
        migrations.CreateModel(
            name="TestAttempt",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("participant_name", models.CharField(db_index=True, max_length=120)),
                ("participant_age", models.PositiveSmallIntegerField()),
                ("composite_iq", models.PositiveSmallIntegerField(db_index=True)),
                ("raw_correct", models.PositiveSmallIntegerField()),
                ("total_questions", models.PositiveSmallIntegerField(default=44)),
                ("accuracy_pct", models.FloatField()),
                ("percentile", models.FloatField()),
                ("elapsed_seconds", models.FloatField(help_text="Stopwatch duration from first answer to submit")),
                ("dominant_category", models.CharField(db_index=True, max_length=60)),
                ("dominant_slug", models.SlugField(max_length=40)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
            ],
            options={
                "ordering": ["-composite_iq", "elapsed_seconds", "-created_at"],
            },
        ),
        migrations.CreateModel(
            name="Question",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=20, unique=True)),
                ("difficulty", models.CharField(choices=[("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")], default="medium", max_length=10)),
                ("prompt", models.TextField()),
                ("options", models.JSONField(help_text="List of 4 option strings")),
                ("correct_index", models.PositiveSmallIntegerField()),
                ("explanation", models.TextField(blank=True)),
                ("category", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="questions", to="iqtest.intelligencecategory")),
            ],
            options={
                "ordering": ["id"],
            },
        ),
        migrations.CreateModel(
            name="AnswerRecord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("question_code", models.CharField(max_length=20)),
                ("selected_index", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("is_correct", models.BooleanField(default=False)),
                ("attempt", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="answers", to="iqtest.testattempt")),
            ],
        ),
        migrations.CreateModel(
            name="CategoryScore",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("category_slug", models.SlugField(max_length=40)),
                ("category_name", models.CharField(max_length=60)),
                ("correct", models.PositiveSmallIntegerField()),
                ("total", models.PositiveSmallIntegerField()),
                ("percentage", models.FloatField()),
                ("category_iq", models.PositiveSmallIntegerField()),
                ("attempt", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="category_scores", to="iqtest.testattempt")),
            ],
            options={
                "ordering": ["id"],
                "unique_together": {("attempt", "category_slug")},
            },
        ),
    ]
