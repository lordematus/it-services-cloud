from model_bakery import baker


class FinTrackViewTestMixin:
    login_url = "/admin/login"

    def get_access_control_test_url(self):
        raise NotImplementedError

    def test_anonymous_user_is_redirected_to_login(self):
        self.client.logout()
        url = self.get_access_control_test_url()
        response = self.client.get(url)
        self.assertRedirects(response, f"{self.login_url}/?next={url}")

    def test_user_without_fintrack_profile_is_forbidden(self):
        user_no_profile = baker.make_recipe("fintrack.tests.user_no_profile")
        self.client.force_login(user_no_profile)
        response = self.client.get(self.get_access_control_test_url())
        self.assertEqual(response.status_code, 403)
