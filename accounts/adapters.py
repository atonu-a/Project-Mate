from django.shortcuts import redirect

from allauth.core.exceptions import ImmediateHttpResponse
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter


class TeamNestSocialAccountAdapter(DefaultSocialAccountAdapter):

    def pre_social_login(self, request, sociallogin):

        if sociallogin.is_existing:
            return


        request.session["google_signup_data"] = sociallogin.serialize()

        raise ImmediateHttpResponse(
            redirect("google_signup")
        )