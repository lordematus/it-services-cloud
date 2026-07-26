import uuid

from django.conf import settings
from django.db import models


def model_upload_to(instance, filename):
    ext = filename.split(".")[-1]
    app_label = instance._meta.app_label
    model_name = instance._meta.model_name
    return f"{app_label}/{model_name}/{uuid.uuid4()}.{ext}"


class Languages(models.TextChoices):
    ITALIAN = "it", "Italian"
    PORTUGUESE = "pt", "Portuguese"
    ENGLISH = "en", "English"


class Levels(models.TextChoices):
    A1 = "A1", "A1"
    A2 = "A2", "A2"
    B1 = "B1", "B1"
    B2 = "B2", "B2"
    C1 = "C1", "C1"
    C2 = "C2", "C2"


class LangLearnProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)


class TextCollection(models.Model):
    profile = models.ForeignKey(
        LangLearnProfile,
        on_delete=models.CASCADE,
        related_name="text_collections",
        null=True,
        blank=True,
    )
    name = models.CharField(max_length=255)
    language = models.CharField(
        max_length=2, choices=Languages.choices, default=Languages.ENGLISH
    )
    level = models.CharField(max_length=2, choices=Levels.choices, default=Levels.A1)

    def __str__(self):
        return f"[{self.id}] {self.name}"


class Text(models.Model):
    collection = models.ForeignKey(
        TextCollection, on_delete=models.CASCADE, related_name="texts"
    )
    name = models.CharField(max_length=255)
    content = models.TextField()
    audio = models.FileField(upload_to=model_upload_to, null=True, blank=True)

    def __str__(self):
        return f"[{self.id}] {self.collection.name}"


class WordCard(models.Model):
    profile = models.ForeignKey(
        LangLearnProfile,
        on_delete=models.CASCADE,
        related_name="word_cards",
        null=True,
        blank=True,
    )
    term = models.CharField(max_length=255)
    meaning = models.CharField(max_length=255, blank=True, default="")
    example = models.CharField(max_length=255, blank=True, default="")
    audio = models.FileField(upload_to=model_upload_to, null=True, blank=True)
    image = models.ImageField(upload_to=model_upload_to, null=True, blank=True)
    level = models.CharField(max_length=2, choices=Levels.choices, default=Levels.A1)
    language = models.CharField(
        max_length=2, choices=Languages.choices, default=Languages.ENGLISH
    )


class PhraseCard(models.Model):
    profile = models.ForeignKey(
        LangLearnProfile,
        on_delete=models.CASCADE,
        related_name="phrase_cards",
        null=True,
        blank=True,
    )
    phrase = models.CharField(max_length=255)
    meaning = models.CharField(max_length=255, blank=True, default="")
    audio = models.FileField(upload_to=model_upload_to, null=True, blank=True)
    language = models.CharField(
        max_length=2, choices=Languages.choices, default=Languages.ENGLISH
    )
