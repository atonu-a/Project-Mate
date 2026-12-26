from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .forms import ChatMessageCreateForm
from .models import ChatGroup, GroupMessage

# ==========================
#       View Chats
# ==========================
@login_required(login_url="signin")
def chat_view(request):
    chat_group = get_object_or_404(ChatGroup, group_name = "TeamNest")
    chat_messages = GroupMessage.objects.select_related(
        'author',
        'author__profile'
    ).filter(group = chat_group).order_by("created_at")

    form = ChatMessageCreateForm(request.POST or None)
    is_htmx = request.headers.get("HX-Request") == "true"

    if request.method == "POST" and form.is_valid():
        message = form.save(commit=False)
        message.author = request.user
        message.group = chat_group
        message.save()

        if is_htmx:
            context = {
                'message': message,
                'msg': message,
                'user': request.user,
            }
            return render(request, 'partials/message.html', context)

        return redirect("chats")

    context = {
        "chat_group":chat_group,
        "chat_messages":chat_messages,
        'form': form,
    }
    return render(request, "chat.html", context)



