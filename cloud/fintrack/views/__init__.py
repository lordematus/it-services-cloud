from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

from fintrack.models import FinTrackProfile


class FinTrackProfileMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = "/admin/login/"

    def test_func(self):
        return FinTrackProfile.objects.filter(user=self.request.user).exists()
