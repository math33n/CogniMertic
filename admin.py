from django.contrib import admin
from .models import IntelligenceCategory, Question, TestAttempt, CategoryScore


@admin.register(IntelligenceCategory)
class IntelligenceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "color")


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("code", "category", "difficulty")
    list_filter = ("category", "difficulty")
    search_fields = ("code", "prompt")


class CategoryScoreInline(admin.TabularInline):
    model = CategoryScore
    extra = 0
    readonly_fields = ("category_name", "correct", "total", "percentage", "category_iq")


@admin.register(TestAttempt)
class TestAttemptAdmin(admin.ModelAdmin):
    list_display = (
        "participant_name",
        "participant_age",
        "composite_iq",
        "dominant_category",
        "accuracy_pct",
        "elapsed_seconds",
        "created_at",
    )
    list_filter = ("dominant_category",)
    search_fields = ("participant_name",)
    inlines = [CategoryScoreInline]
