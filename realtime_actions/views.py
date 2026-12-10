from django.shortcuts import render, get_object_or_404, redirect
from .models import Notification
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator

from home.utils import time_ago

# ==============================
#       Notification page
# ==============================
@login_required(login_url="signin")
def notification_view(request):
    notifications = Notification.objects.filter(
        recipient = request.user
    )
    for notice in notifications:
        notice.created_at_ago = time_ago(notice.created_at)
        
    paginator = Paginator(notifications, 5)
    page_no = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_no)
    
    context = {
        "notifications" : page_obj,
        "page_obj":page_obj,

    }
    if request.headers.get('HX-Request'):
        return render(request, "partials/notification.html", context)
    return render(request, "notifications-page.html", context)


# ==============================
#       read/unread check
# ==============================
@login_required(login_url="signin")
def read_notice(request, pk):
    notification = get_object_or_404(
        Notification, pk=pk, recipient = request.user
    )
    notification.is_read = True
    notification.save(update_fields=["is_read"])
    return redirect(notification.target_url)



# ==============================
#    Mark all as read/unread
# ==============================
@login_required(login_url="signin")
def mark_as_read(request):
    if request.method == "POST":
        Notification.objects.filter(
            recipient = request.user,
            is_read = False,
        ).update(is_read=True)
        
    return redirect("notifications")