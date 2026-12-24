from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from .forms import RegistrationForm, GoogleSignupForm
from allauth.socialaccount.models import SocialLogin
from django.views.decorators.cache import never_cache
from .models import *
from projects.models import Project, ProjectMember
from interactions.models import JoinRequest, Follow
from realtime_actions.models import Notification
from home.views import get_posts
from django.db.models import Count, Q, Prefetch, F, Value, Case, When, ExpressionWrapper, FloatField, Max, Avg
from django.core.paginator import Paginator
from datetime import timedelta
from phonenumber_field.phonenumber import to_python
from .decorators import whatsapp_required


# ======================
#       Registration
# ======================
@never_cache
def signup(request):

    if request.method == "POST":
        user_form = RegistrationForm(request.POST)

        if user_form.is_valid():
            user = user_form.save(commit=False)
            user.first_name = user_form.cleaned_data.get("first_name")
            user.last_name = user_form.cleaned_data.get("last_name")
            user.email = user_form.cleaned_data.get("email")
            user.save()

            login(request, user)

            messages.success(
                request,
                "Account created and logged in successfully!"
            )
            request.session["allow_complete_profile"] = True
            return redirect("complete_profile")

    else:
        user_form = RegistrationForm()

    context = {
        'user_form':user_form,
        "google_signup":False
    }
    return render(request,"signup.html",context)


# ======================
# Google  Registration
# ======================
@never_cache
def google_signup(request):
    google_data = request.session.get("google_signup_data")
    if google_data:
        try:
            sociallogin = SocialLogin.deserialize(google_data)
        except (ValueError, KeyError, TypeError):
            request.session.pop("google_signup_data", None)
            messages.error(request, "Google signup session expired.")
            return redirect("signup")

        # Only accept Google accounts with a verified email
        verified_email = next(
            (
                item.email
                for item in sociallogin.email_addresses
                if item.verified
            ),
            None,
        )

        if sociallogin.provider.id != "google" or not verified_email:
            request.session.pop("google_signup_data", None)
            messages.error(request, "Invalid Google signup session.")
            return redirect("signup")

        initial_data = {
            "first_name": sociallogin.user.first_name,
            "last_name": sociallogin.user.last_name,
            "username": sociallogin.user.username,
            "email": verified_email,
        }

        if request.method == "POST":
            user_form = GoogleSignupForm(
                request.POST,
                initial=initial_data,
            )

            if user_form.is_valid():
                user = sociallogin.user

                user.first_name = user_form.cleaned_data["first_name"]
                user.last_name = user_form.cleaned_data["last_name"]
                user.username = user_form.cleaned_data["username"]
                user.email = verified_email
                user.set_unusable_password()

                sociallogin.save(request)

                login(
                    request,
                    user,
                    backend="allauth.account.auth_backends.AuthenticationBackend",
                )

                request.session.pop("google_signup_data", None)

                messages.success(
                    request,
                    "Account created successfully!"
                )
                request.session["allow_complete_profile"] = True
                return redirect("complete_profile")

        else:
            user_form = GoogleSignupForm(initial=initial_data)

        return render(
            request,
            "signup.html",
            {
                "user_form": user_form,
                "google_signup": True,
            },
        )


# ======================
#  Profile Completeion
# ======================
@login_required(login_url="signin")
def complete_profile(request):
    if not request.session.get("allow_complete_profile"):
        # messages.warning(request, "To edit your profile click the pencil icon from your profile.")
        print("COMPLETE PROFILE BLOCKED")
        print(request.session.get("allow_complete_profile"))
        return redirect("home")
                               
    profile, created = Profile.objects.get_or_create(
        user = request.user
    )
    
    if request.method == "POST":
        country_code = request.POST.get("country_code")
        phone_no = request.POST.get("whatsapp","")
        full_number = f"{country_code}{phone_no}"
        whatsapp = to_python(full_number)
        
        if not whatsapp or not whatsapp.is_valid():
            messages.error(request, "Invalid Whatsapp number")
            return redirect("complete_profile")
        else:
            profile.whatsapp = whatsapp
            profile.save()
        
        profile.headline = request.POST.get("headline", "")
        profile.linkedin = request.POST.get("linkedin","")
        profile.location = request.POST.get("location","")
        profile.url = request.POST.get("url","")
        profile.institute = request.POST.get("institute", "")
        profile.github = request.POST.get("github", "")
        profile.bio = request.POST.get("bio", "")

        
        profile_pic = request.FILES.get("profile_pic")
        if profile_pic:
            profile.profile_pic = profile_pic
        cover_pic = request.FILES.get("cover_pic")
        if cover_pic:
            profile.cover_pic = cover_pic
        
        
        profile.save()
        
        selected_fields = request.POST.get("fields", "")
        profile.fields.clear()
        
        if selected_fields:
            field_names = selected_fields.split(",")

            for field_name in field_names:
                field, created = Field.objects.get_or_create(
                    name=field_name.strip()
                )

                profile.fields.add(field)
                
                
        skills = request.POST.get("skills", "")

        profile.skills.clear()

        if skills:
            skill_names = skills.split(",")

            for skill_name in skill_names:
                skill, created = Skill.objects.get_or_create(
                    name=skill_name.strip()
                )

                profile.skills.add(skill)
                
        messages.success(request, "Profile Created Successfully.")
        request.session.pop("allow_complete_profile", None)
        return redirect("profile", request.user.username)
    
    context = {
        "profile":profile
    }
    
    
    return render(request, "profile-setup.html", context)


# ======================
#       Signout
# ======================
@login_required(login_url="signin")
def signout(request):
    logout(request)
    messages.success(request, "Logged out successfully!")
    return redirect('signin')


# ======================
#       Signin
# ======================
def signin(request):
    redirect_url = request.META.get('HTTP_REFERER', '/')
    if request.method == "POST":
        user_form = AuthenticationForm(request, data=request.POST)
        if user_form.is_valid():
            user = user_form.get_user()
            login(request, user)
            messages.success(request, "Logged in successfully!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
       
    else:
        user_form = AuthenticationForm()
       
    context = {
        'user_form':user_form
    }
    return render(request, "signin.html", context)


# ======================
#     User  Profile
# ======================
@whatsapp_required
def profile(request, username, show_reviews=False):
    profile = get_object_or_404(
        Profile.objects.select_related('user').prefetch_related(
            Prefetch(
                "reviews",
                queryset=ProfileReview.objects.select_related(
                    "reviewer",
                    "reviewer__profile"
                )
            )
        ).annotate(
            followers_count=Count('user__followers', distinct=True),
            following_count=Count('user__following', distinct=True)
        ), 
        user__username=username
    )
    user = profile.user
    projects = get_posts(user, user=user)
    is_following = False
    followers_count = profile.followers_count
    following_count = profile.following_count
    
    if request.user.is_authenticated:
        is_following = Follow.objects.filter(follower=request.user, following=profile.user).exists()
        project_ids = [project.id for project in projects]
        member_ids = set(ProjectMember.objects.filter(
            project_id__in = project_ids,
            user = request.user
        ).values_list("project_id", flat=True))
        
        join_requests = {
            join_request.project_id : join_request
            for join_request in JoinRequest.objects.filter(
                project_id__in = project_ids,
                user = request.user
            ).order_by("-id")
        }
        
        for project in projects:
            project.is_following = is_following
            project.is_member = (project.id in member_ids)
            project.join_request = (join_requests.get(project.id))
        
        
        if request.user !=user:
            today = timezone.now().date()
            already = ProfileView.objects.filter(profile = user.profile, viewer = request.user, viewed_at = today).exists()
            
            if not already:
                ProfileView.objects.create(profile=user.profile, viewer=request.user)

    page_obj = Paginator(projects, 1).get_page(request.GET.get("page", 1))
    
    review_stats = ProfileReview.objects.filter(
        profile=profile
    ).aggregate(
        average_rating=Avg("rating"),
        total_reviews=Count("id")
    )

    star_distribution = (
        ProfileReview.objects.filter(profile=profile)
        .values("rating")
        .annotate(total=Count("id"))
        .order_by("-rating")
    )
    user_review = None
    if request.user.is_authenticated and request.user != user:
        user_review = ProfileReview.objects.filter(
            profile=profile, reviewer=request.user
        ).first()
        
    context = {
        "projects": page_obj,
        "page_obj": page_obj,
        "project_count": projects.count(),
        "date_joined": user.date_joined,
        # "is_following": is_following,
        "followers_count" : followers_count,
        "following_count" : following_count,
        "show_reviews": show_reviews,
        "average_rating": review_stats["average_rating"] or 0,
        "total_reviews": review_stats["total_reviews"],
        "reviews": profile.reviews.all(),
        "star_distribution": star_distribution,
        "user_review": user_review,
    }

    if request.headers.get("HX-Request"):
        return render(request, "posts.html", context)

    if request.user == user:
        context["profile"] = profile
        return render(request, "profile.html", context)

    context.update({
        "public_profile": user,
        "is_following" : is_following

    })
    return render(request, "public-profile.html", context)


# ==================================
#     Review an User  Profile
# ==================================
@login_required(login_url="signin")
@require_POST
@whatsapp_required
def profile_review(request, username):
    profile = get_object_or_404(Profile, user__username = username)
    if request.user == profile.user:
        messages.warning(request, "You cannot review your own profile.")
        return redirect("profile", username)
    
    
    rating = request.POST.get("rating")
    msg = request.POST.get("review", "").strip()
    
    reviews, created = ProfileReview.objects.get_or_create(
        rating = rating,
        review_msg = msg,
        reviewer = request.user,
        profile= profile
    )
    if not created :
        reviews.rating = rating
        reviews.review_msg = msg
        reviews.save(update_fields=["rating", "review_msg"])
        
    Notification.objects.create(
            recipient=profile.user,
            actor=request.user,
            notification_type=Notification.NotificationType.PROFILE_REVIEW,
            content=f"{request.user} has rated your profile. Check it out!",
            target_url=f"/profile/{username}/reviews/",
        )
    messages.success(request, "Review has been sent to user.")
    return redirect("profile", username)


# ===========================
#     Verify Owner
# ===========================
def verify_owner(request):
    return render(request, 'password-reset-form.html')


# ==================================
#     Changing Passoword
# ==================================
def change_password(request):
    return render(request, 'change-password.html')

# ======================
#    Profile Edit
# ======================
@login_required(login_url="signin")
def edit_profile(request):
    profile = Profile.objects.get(user=request.user)

    selected_fields = list(
        profile.fields.values_list("name", flat=True)
    )
    whatsapp = str(profile.whatsapp or "")

    country_code = "+880"
    phone_number = whatsapp

    if whatsapp.startswith("+880"):
        country_code = "+880"
        phone_number = whatsapp[4:]

    elif whatsapp.startswith("+91"):
        country_code = "+91"
        phone_number = whatsapp[3:]

    if request.method == "POST":

        # Full Name
        full_name = request.POST.get("full_name", "").strip()
        name_parts = full_name.split(" ", 1)

        request.user.first_name = name_parts[0] if name_parts else ""
        request.user.last_name = name_parts[1] if len(name_parts) > 1 else ""
        request.user.save()
        
        country_code = request.POST.get("country_code")
        phone_number = request.POST.get("whatsapp", "")

        full_number = f"{country_code}{phone_number}"
        whatsapp = to_python(full_number)

        if not whatsapp or not whatsapp.is_valid():
            messages.error(request, "Invalid WhatsApp number.")
            return redirect("edit_profile")

        profile.whatsapp = whatsapp

        # Profile information
        profile.headline = request.POST.get("headline", "")
        profile.linkedin = request.POST.get("linkedin", "")
        profile.location = request.POST.get("location", "")
        profile.url = request.POST.get("url", "")
        profile.institute = request.POST.get("institute", "")
        profile.github = request.POST.get("github", "")
        profile.bio = request.POST.get("bio", "")

        # Profile picture
        profile_pic = request.FILES.get("profile_pic")
        cover_pic = request.FILES.get("cover_pic")

        if profile_pic:
            profile.profile_pic = profile_pic
        
        if cover_pic:
            profile.cover_pic = cover_pic

        profile.save()

        # Fields
        profile.fields.clear()

        fields = request.POST.get("fields", "")

        if fields:
            for field_name in fields.split(","):
                field_name = field_name.strip()

                if field_name:
                    field, created = Field.objects.get_or_create(
                        name=field_name
                    )
                    profile.fields.add(field)

        # Skills
        profile.skills.clear()

        skills = request.POST.get("skills", "")

        if skills:
            for skill_name in skills.split(","):
                skill_name = skill_name.strip()

                if skill_name:
                    skill, created = Skill.objects.get_or_create(
                        name=skill_name
                    )
                    profile.skills.add(skill)

        messages.success(request, "Profile updated successfully.")

        return redirect("profile", request.user.username)

    return render(request, "edit-profile.html", {
        "profile": profile,
        "selected_fields": selected_fields,
        "country_code": country_code or "+880",
        "phone_number": phone_number,
    })       
    

# =================================
#    Change Profile Privacy
# =================================

@login_required(login_url="signin")
def change_privacy(request):
    profile=request.user.profile
    privacy_list = ["Public", "Private"]
    if request.user == profile.user:
        if request.method == "POST":
            profile.privacy = request.POST.get('privacy')
            
            profile.save()
            messages.success(request, "Privacy settings have been changed.")
            return redirect("settings") 
    
    else:
        messages.error(request, "You are not the authorized user.")
        
    context = {
        "list": privacy_list
    }
    
    return render(request,"settings.html", context)      
            

# ======================
#    Dashboard
# ======================

@login_required(login_url="signin")
def dashboard(request):
    user = request.user
    profile = user.profile
    request.profile = profile
    now = timezone.now()
    
    # Skill matches
    skill_stats = (
        Project.objects.filter(status="Open")
        .exclude(owner_name=user)
        .annotate(
            required_count=Count("required_skills", distinct=True),
            matched_count=Count(
                "required_skills",
                filter=Q(required_skills__profiles=profile),
                distinct=True,
            ),
        )
        .annotate(
            match_ratio=Case(
                When(required_count=0, then=Value(0.0)),
                default=ExpressionWrapper(
                    F("matched_count") * Value(1.0) / F("required_count"),
                    output_field=FloatField(),
                ),
                output_field=FloatField(),
            )
        )
        .aggregate(
            skill_matches=Count("id", filter=Q(matched_count__gt=0)),
            top_match=Max("match_ratio"),
        )
    )
    skill_matches = skill_stats["skill_matches"]
    top_match = round((skill_stats["top_match"] or 0) * 100)
     
    # +N this month
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    new_this_month = (
        Project.objects.filter(owner_name=user, created_at__gte=month_start.date()).count()
        + ProjectMember.objects.filter(user=user, joined_at__gte=month_start)
            .exclude(project__owner_name=user).count()
    )
    
    
    # Trending projects/posts
    projects = Project.objects.select_related(
            "owner_name", "owner_name__profile"
        ).prefetch_related(
            "required_skills"
        ).annotate(
            members_count=Count("members", distinct=True),
            likes_count=Count("likes", distinct=True),
            comments_count=Count("comments", distinct=True)
        )
    top_projects = projects.order_by("-likes_count", "-id")[:2]

    
    # Total Projects of user
    total_projects = projects.filter(owner_name = request.user).count()
    
    
    # Profile Views Count
    views = ProfileView.objects.filter(profile=profile)
    
    week_ago, two_weeks_ago = now - timedelta(days=7), now - timedelta(days=14)
    
    view_stats = views.aggregate(
        total=Count("id"),
        this_week=Count("id", filter=Q(viewed_at__gte=week_ago)),
        last_week=Count(
            "id", filter=Q(viewed_at__gte=two_weeks_ago, viewed_at__lt=week_ago)
        ),
    )
    views_this_week = view_stats["this_week"]
    views_last_week = view_stats["last_week"]
    views_change = (round((views_this_week - views_last_week) / views_last_week * 100)
        if views_last_week else None)
    

    context = {
        'total_projects' : total_projects,
        'top_projects' : top_projects,
        "total_views" : view_stats["total"],
        "views_this_week" : views_this_week,
        "views_change": views_change,
        "new_this_month": new_this_month,
        "skill_matches": skill_matches,
        "top_match": top_match
    }
    return render(request, "dashboard.html", context)
