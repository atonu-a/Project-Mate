from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.db.models import Exists
from accounts.models import Profile
from accounts.views import signin
from home.views import get_posts
from .models import JoinRequest, Follow, Like, Save, Comment, CommentLike
from projects.views import project_detail
from projects.models import Project, ProjectMember
from realtime_actions.models import Notification
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from accounts.decorators import whatsapp_required

# ===========================
#   Join Request Sending
# ===========================
@login_required(login_url="signin")
def send_request(request, slug):
    project = get_object_or_404(Project, slug = slug)
    next_url = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        next_url = project.get_absolute_url()
    
    if request.method == "POST":
        
        # Already Member?
        already_member = ProjectMember.objects.filter(project = project, user = request.user).exists()
        if already_member:
            messages.warning(request, "You are already a member of this project!")
            return redirect(next_url)
        
        
        # Already Requested?
        already_requested = JoinRequest.objects.filter(project=project, user=request.user, status="Pending").exists()       
        if already_requested:
            return redirect(next_url)
        
        JoinRequest.objects.create(
            project = project,
            user = request.user,
            msg = request.POST.get("msg", "")
        )
        Notification.objects.create(
            recipient=project.owner_name,
            actor=request.user,
            project = project,
            notification_type=Notification.NotificationType.NEW_JOIN_REQUEST,
            content=f"{request.user} has request to join in {project}",
            target_url=f"/requests",
        )
        messages.success(request, "Join request sent!")
        
        
    return redirect(next_url)


# ===========================
#   Join Request Sending
# ===========================
@login_required(login_url='signin')
def cancel_request(request, id, slug):
    join_req = get_object_or_404(JoinRequest, id = id)
    if join_req.user == request.user:
        join_req.delete()
        messages.success(request, "Request Cancelled")
    else:
        messages.error(request, "You're not authorized to cancel this request.")
    return redirect("project_detail", slug = join_req.project.slug)


# ===========================
#   Join Request Checking
# ===========================
@login_required(login_url="signin")
def join_requests(request):
    requests = JoinRequest.objects.filter(
        project__owner_name = request.user,
        status="Pending"
    ).select_related("user", "project")
    context = {
        "requests" : requests,
    }
    
    
    return render(request, "requests.html", context)


# ===========================
#   Join Request Accepting
# ===========================
@login_required(login_url="signin")
def accept_request(request, request_id):
    
    
    join_request = get_object_or_404(JoinRequest, id=request_id)
    member_count = ProjectMember.objects.filter(
        project=join_request.project
        ).count()
    
    if join_request.project.owner_name != request.user:
            return redirect("requests")
        
        
    if member_count >= join_request.project.team_size:
        join_request.status = "Rejected"
        join_request.save()
        messages.warning(request, "Team is already full. Request rejected")
        return redirect("requests")
    
    
    if request.method == "POST":
        ProjectMember.objects.create(
            project = join_request.project,
            user = join_request.user,
            role = "Member"
        )
        
        join_request.status = "Accepted"
        Notification.objects.create(
            recipient=join_request.user,
            actor=request.user,
            project = join_request.project,
            notification_type=Notification.NotificationType.REQUEST_ACCEPTED,
            content=f"Your join request for {join_request.project} has been accepted",
            target_url=f"/{join_request.project.slug}",
        )
        messages.success(request, f"Accepted request from {join_request.user}")
        join_request.save()
        
    return redirect("requests")



# ===========================
#   Join Request Rejecting
# ===========================
@login_required(login_url="signin")
def reject_request(request, request_id):
    join_request = get_object_or_404(JoinRequest, id=request_id)
    
    
    if join_request.project.owner_name != request.user:
        return redirect("requests")
    
    if request.method == "POST":
        
        join_request.status = "Rejected"
        messages.success(request, f"Rejected request from {join_request.user.first_name} {join_request.user.last_name}")
        join_request.save()
        
    return redirect("requests")


# ===========================
#   Remove a Member
# ===========================
def remove_member(request, slug, username):
    project = get_object_or_404(Project, slug=slug)
    if request.method == "POST":
        

        member = get_object_or_404(ProjectMember, project=project, user__username = username)

        is_owner = project.owner_name == request.user 
        if not is_owner:
            messages.error(request, "You are not authorized to remove anyone from a project.")
            return redirect("project_detail", slug=project.slug)
        if member.user == project.owner_name:
            messages.warning(request, "You cannot leave from your own project.")
            return redirect("project_detail", slug=project.slug)
        member.delete()
        JoinRequest.objects.filter(
            project = project,
            user = member.user,
            status = "Accepted"
        ).update(status = "Cancelled")
        Notification.objects.create(
            recipient=member.user,
            actor=request.user,
            project = project,
            notification_type=Notification.NotificationType.TEAM_REMOVED,
            content=f"You have been removed from {project}",
            target_url=f"/{project.slug}/",
        )  
        
        messages.success(request, f"You have successfully removed {member.user.username}")

    return redirect("project_detail", slug=project.slug)


# ===========================
#   Leave From a Project
# ===========================
@login_required(login_url="signin")
def leave_project(request, slug):
    if request.method == "POST":
        user = request.user
        project = get_object_or_404(Project, slug=slug)
        is_owner = project.owner_name == user
        is_member = ProjectMember.objects.filter(
            project=project,
            user= user
        ).exists()

        if is_member:
            if is_owner:
                messages.error(request, "You cannot leave from your own project!")
                return redirect("project_detail", slug)

            else :
                project.members.get(user=user).delete()
                JoinRequest.objects.filter(
                    project = project,
                    user = user,
                    status = "Accepted"
                    ).update(status = "Cancelled")
                messages.success(request, "You left the team!")
                return redirect("project_detail", slug)
        
        else :
            messages.warning(request, "You are not a member of this project!")
        
    return redirect("project_detail", slug)
  
    
# ===========================
#   Following an User
# ===========================
@login_required(login_url="signin")
@whatsapp_required
def toggle_follow(request, username):
    redirect_url = request.META.get('HTTP_REFERER', '/')
    if request.method=='POST':
        targeted_user = get_object_or_404(User, username=username)

        if request.user == targeted_user:
            return redirect(redirect_url, username=username)

        follow, created = Follow.objects.get_or_create(
            follower = request.user, 
            following = targeted_user

        )
        if created:
            messages.success(request, f"Followed {targeted_user.first_name} {targeted_user.last_name}")
            
            
            Notification.objects.create(
                recipient=targeted_user,
                actor=request.user,
                notification_type=Notification.NotificationType.NEW_FOLLOWER,
                content=f"{request.user} started following you.",
                target_url=f"/profile/{request.user.username}",
            )
        
        if not created :
            follow.delete()
            messages.success(request, f"Unfollowed {targeted_user.first_name} {targeted_user.last_name}")
    return redirect(redirect_url, username=username)



# ===========================
#   Showing Connections
# ===========================
@login_required(login_url="signin")
def connections(request, username) :
    profile = get_object_or_404(Profile.objects.select_related('user'), user__username = username)
    user = profile.user
    followers = user.followers.select_related('follower__profile').all()
    following = user.following.select_related('following__profile').all()
    
    context = {
        "profile":profile,
        "followers" : followers,
        "following" : following
    }
    return render(request, "connections.html", context)

# ===========================
#   Like/Dislike to a post
# ===========================

def like_project(request, slug):
    if not request.user.is_authenticated:
        return JsonResponse({
            "success":False,
            "login_required":True,
            "login_url":f"/signin/?next={request.path}"
        }, status=401)
        
    project = get_object_or_404(Project, slug = slug)    
    if request.method == "POST":
        project = get_object_or_404(Project, slug = slug)
        
        like, created = Like.objects.get_or_create(
            project = project,
            user = request.user
        )
        if created and request.user != project.owner_name:
            Notification.objects.create(
                recipient=project.owner_name,
                actor=request.user,
                project = project,
                notification_type=Notification.NotificationType.PROJECT_LIKE,
                content=f"{request.user} has reacted to your project.",
                target_url=f"/{project.slug}/",
            )   
        
        if not created:
            like.delete()
            
        is_liked = project.likes.filter(user = request.user).exists()
    return JsonResponse({
        "success" : True,
        "liked" : created,
        "likes_count" : project.likes.count(),
        "is_liked" : is_liked
    })
      

# ===========================
#   Save/Unsave a Post
# ===========================
def save_project(request, slug):
    user = request.user if request.user.is_authenticated else None
    if not user:
        return JsonResponse({
            "success" : False,
            "login_required" :True,
            "login_url":f"/signin/?next={request.path}"
        }, status = 401)
        
    project = get_object_or_404(Project, slug = slug)    
    if request.method == "POST":
        
        
        save, created = Save.objects.get_or_create(
            project = project,
            user = user
        )
        if created:
            msg = "Project saved!"
        
        if not created:
            save.delete()
            msg="Project unsaved!"
            
        is_saved = project.saves.filter(user = user).exists()
   
    return JsonResponse({
        "success" : True,
        "saved" : created,
        "is_saved" : is_saved,
        "msg" : msg
    })


# ===========================
#   View Saved Page
# ===========================
@login_required(login_url="signin")
def saved_page(request, username):
    if request.user.username != username:
        messages.warning(request, "You cannot visit other user saved page.")
        return redirect("saved", username=request.user.username)

    projects = get_posts(user=request.user).filter(is_saved = True)
        
    context = {
        "projects" : projects
    }
    return render(request, "saved.html" ,context)



# ===========================
#   Comment on a Post
# ===========================

@login_required(login_url="signin")
def create_comment(request, slug):
    user = request.user if request.user.is_authenticated else None
    
    if not user:
        return JsonResponse({
            "success" : False,
            "login_required" : True,
            "login_url" : f"/signin/?next={request.path}"
        }, status=401)
        
    project = get_object_or_404(Project, slug = slug)
    if request.method == "POST":
        project = get_object_or_404(Project, slug = slug)
        input_comment = request.POST.get("input_comment", "").strip()
        
        comment = Comment.objects.create(
            user = user,
            project = project,
            commented_text = input_comment
        )
        if request.user != project.owner_name:
            Notification.objects.create(
                recipient=project.owner_name,
                actor=request.user,
                project = project,
                notification_type=Notification.NotificationType.PROJECT_COMMENT,
                content=f"{request.user} has commented on {project}",
                target_url=f"/{project.slug}/",
            )
        
        return JsonResponse({
            "success" : True,
            "html": render_to_string(
                "comments.html",
                {"comment": comment, "project": project},
                request=request,
            ),
            "comment" : {
                "id" : comment.id,
                "commented_text" : comment.commented_text,
                "project": comment.project.slug,
                "full_name": (
                    f"{comment.user.first_name} "
                    f"{comment.user.last_name}"
                ).strip(),
                "profile_pic" : (
                    comment.user.profile.profile_pic_url
                ),

                "created_at" : comment.created_at.isoformat(),
                
            }
        }, status=201)



# ===========================
#   Reply on a Comment
# ===========================        
@login_required(login_url='signin')     
def create_reply(request, id, slug):
    user = request.user if request.user.is_authenticated else None
    
    if not user:
        return JsonResponse({
            "success":False,
            "login_required":True,
            "login_url" : f"/signin/?next={request.path}"
        }, status = 401)
        
    comment = get_object_or_404(Comment, id = id)
    project = get_object_or_404(Project, slug=slug)
    if request.method == "POST":
        input_comment = request.POST.get("input_comment", "").strip()
        reply = Comment.objects.create(
            user = user,
            parent = comment,
            commented_text = input_comment,
            project=project
            
        )
        if user != comment.user:
            Notification.objects.create(
                recipient=comment.user,
                actor=user,
                notification_type = Notification.NotificationType.COMMENT_REPLY,
                content = f"{user} has replied to your comment",
                target_url=f"/{project.slug}#comments" 
            )
            
        return JsonResponse({
            "success":True,
            "html": render_to_string(
                "comments.html",
                {"comment": reply, "project": project, "is_reply": True},
                request=request,
            ),
            "comment": {
                "id" : reply.id,
                "commented_text" : reply.commented_text,
                "project": reply.project.slug,
                "full_name": (
                    f"{reply.user.first_name} "
                    f"{reply.user.last_name}"
                ).strip(),
                "profile_pic" : (
                    reply.user.profile.profile_pic_url
                ),
                
                "created_at" : reply.created_at.isoformat()
            }
        }, status = 201)


# ===========================
#   Delete a Comment
# ===========================
@login_required(login_url="signin")
def delete_comment(request, id, slug):
    comment = get_object_or_404(Comment, id = id)
    project = get_object_or_404(Project , slug = slug)
    if comment.user == request.user:
        comment.delete()
        messages.success(request, "Comment Deleted Successfully.")
    return redirect("project_detail", slug = slug)


# ===========================
#   Edit a Comment
# ===========================
@login_required(login_url="signin")
def edit_comment(request, id, slug):
    project = get_object_or_404(Project, slug = slug)
    comment = get_object_or_404(Comment, id = id)
    
    if request.method == "POST":
        if comment.user == request.user:
            comment.commented_text = request.POST.get('commented_text')
            comment.is_edited = True
            comment.save()
            
    
        return JsonResponse({
            "success":True,
            "html": render_to_string(
                "comments.html",
                {"comment": comment, "project": project},
                request=request,
            ),
            "comment": {
                "id" : comment.id,
                "commented_text" : comment.commented_text,
                "project": comment.project.slug,
                "full_name": (
                    f"{comment.user.first_name} "
                    f"{comment.user.last_name}"
                ).strip(),
                "profile_pic" : (
                    comment.user.profile.profile_pic_url
                ),

                "created_at" : comment.created_at.isoformat()
            }
        }, status = 201)
    
    
# ===========================
#   Like a Comment
# ===========================
@require_POST
def like_comment(request, comment_id):
    if not request.user.is_authenticated:
        return JsonResponse({
            "success":False,
            "login_required":True,
            "login_url":f"/signin/?next={request.path}"
            }, status = 401
        )
    comment = get_object_or_404(
        Comment, id = comment_id
    )
    like, created = CommentLike.objects.get_or_create(
        comment = comment,
        user = request.user
    )
    if created and request.user != comment.user:
        Notification.objects.create(
            recipient = comment.user,
            actor = request.user,
            project = comment.project,
            notification_type=Notification.NotificationType.COMMENT_LIKE,
            content=f"{request.user} has reacted to your comment.",
            target_url=f"/{comment.project.slug}/#comments",
        )
    if not created:
        like.delete()
        
    is_liked = comment.likes.filter(user = request.user).exists()
    
    return JsonResponse({
        "success":True,
        "liked": created,
        "likes_count": comment.likes.count(),
        "is_liked" : is_liked
    })