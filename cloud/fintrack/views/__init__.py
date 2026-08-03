from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

from fintrack.models import FinTrackProfile


class FinTrackProfileMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = "/admin/login/"

    def test_func(self):
        return FinTrackProfile.objects.filter(user=self.request.user).exists()


class UserFormKwargsMixin:
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs
