from django import forms
from django.contrib import admin
from django.db import models

from langlearn.models import Text, TextCollection


@admin.register(TextCollection)
class TextCollectionAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "language", "level")
    search_fields = ("name",)
    list_filter = ("language", "level")


@admin.register(Text)
class TextAdmin(admin.ModelAdmin):
    list_display = ("id", "collection", "name", "audio")
    search_fields = ("content", "name")
    list_filter = ("collection__language", "collection__level")
    formfield_overrides = {
        models.TextField: {"widget": forms.Textarea(attrs={"rows": 20, "cols": 150})},
    }
