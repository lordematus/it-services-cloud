from django.db.models import TextChoices
from django.views.generic import TemplateView

from fintrack.views import FinTrackProfileMixin


class TemplateName(TextChoices):
    HOME = "fintrack/home.html"


class URLName(TextChoices):
    HOME = "fintrack:home"


class HomeView(FinTrackProfileMixin, TemplateView):
    template_name = TemplateName.HOME
