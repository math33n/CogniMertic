from django.db import models


class IntelligenceCategory(models.Model):
    slug = models.SlugField(unique=True, max_length=40)
    name = models.CharField(max_length=60)
    color = models.CharField(max_length=16, default="#4f46e5")
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["id"]
        verbose_name_plural = "Intelligence Categories"

    def __str__(self):
        return self.name


class Question(models.Model):
    DIFFICULTY_CHOICES = [
        ("easy", "Easy"),
        ("medium", "Medium"),
        ("hard", "Hard"),
    ]
    code = models.CharField(max_length=20, unique=True)
    category = models.ForeignKey(
        IntelligenceCategory, on_delete=models.CASCADE, related_name="questions"
    )
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default="medium")
    prompt = models.TextField()
    options = models.JSONField(help_text="List of 4 option strings")
    correct_index = models.PositiveSmallIntegerField()
    explanation = models.TextField(blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.code} ({self.category.name})"


class TestAttempt(models.Model):
    participant_name = models.CharField(max_length=120, db_index=True)
    participant_age = models.PositiveSmallIntegerField()
    composite_iq = models.PositiveSmallIntegerField(db_index=True)
    raw_correct = models.PositiveSmallIntegerField()
    total_questions = models.PositiveSmallIntegerField(default=44)
    accuracy_pct = models.FloatField()
    percentile = models.FloatField()
    elapsed_seconds = models.FloatField(help_text="Stopwatch duration from first answer to submit")
    dominant_category = models.CharField(max_length=60, db_index=True)
    dominant_slug = models.SlugField(max_length=40)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-composite_iq", "elapsed_seconds", "-created_at"]

    def __str__(self):
        return f"{self.participant_name} (Age {self.participant_age}) - IQ {self.composite_iq}"


class CategoryScore(models.Model):
    attempt = models.ForeignKey(
        TestAttempt, on_delete=models.CASCADE, related_name="category_scores"
    )
    category_slug = models.SlugField(max_length=40)
    category_name = models.CharField(max_length=60)
    correct = models.PositiveSmallIntegerField()
    total = models.PositiveSmallIntegerField()
    percentage = models.FloatField()
    category_iq = models.PositiveSmallIntegerField()

    class Meta:
        unique_together = ("attempt", "category_slug")
        ordering = ["id"]


class AnswerRecord(models.Model):
    attempt = models.ForeignKey(
        TestAttempt, on_delete=models.CASCADE, related_name="answers"
    )
    question_code = models.CharField(max_length=20)
    selected_index = models.PositiveSmallIntegerField(null=True, blank=True)
    is_correct = models.BooleanField(default=False)
