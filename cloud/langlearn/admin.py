from django import forms
from django.contrib import admin
from django.db import models

from langlearn.models import (
    LangLearnProfile,
    PhraseCard,
    Text,
    TextCollection,
    WordCard,
)


@admin.register(LangLearnProfile)
class LangLearnProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user")
    search_fields = ("user__username", "user__email")


@admin.register(TextCollection)
class TextCollectionAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "language", "level")
    search_fields = ("name",)
    list_filter = ("language", "level")


@admin.register(Text)
class TextAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "collection", "audio")
    search_fields = ("name", "collection__name")
    list_filter = ("collection__language", "collection__level")
    formfield_overrides = {
        models.TextField: {"widget": forms.Textarea(attrs={"rows": 20, "cols": 150})},
    }


@admin.register(WordCard)
class WordCardAdmin(admin.ModelAdmin):
    list_display = ("id", "term", "meaning", "example", "level", "language")
    search_fields = ("term", "meaning", "example")
    list_filter = ("level", "language")


@admin.register(PhraseCard)
class PhraseCardAdmin(admin.ModelAdmin):
    list_display = ("id", "phrase", "meaning", "language")
    search_fields = ("phrase",)
    list_filter = ("language",)
