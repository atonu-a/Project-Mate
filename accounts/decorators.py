from django.shortcuts import redirect
from django.contrib import messages

def whatsapp_required(view_func):

    def wrapper(request, *args, **kwargs):

        profile = request.user.profile

        if not profile.whatsapp:
            messages.warning(request, "Please add a Whatsapp number to your profile to stay connected with your connections.")
            return redirect("edit_profile")

        return view_func(request, *args, **kwargs)

    return wrapper