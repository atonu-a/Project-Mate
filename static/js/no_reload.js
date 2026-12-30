/* ---------- Like, Save Post Without Page Refreshing ---------- */
function refreshLucideIcons() {
  if (typeof lucide !== "undefined") lucide.createIcons();
}

document.addEventListener("submit", async (e) => {
  const form = e.target;

  if (
    !form.classList.contains("like-form") &&
    !form.classList.contains("save-form") &&
    !form.classList.contains("comment-form") &&
    !form.classList.contains("reply-form") &&
    !form.classList.contains("comment-like-form") &&
    !form.classList.contains("comment__edit-form")
  ) {
    return;
  }
  e.preventDefault();

  // Like Form Logic
  if (form.classList.contains("like-form")) {
    const response = await fetch(form.action, {
      method: "POST",
      headers: {
        "X-CSRFToken": form.querySelector("[name=csrfmiddlewaretoken]").value,
      },
    });
    const data = await response.json();
    if (data.login_required) {
      window.location.href = data.login_url;
      return;
    }
    if (!data.success) {
      showToast(data.message, "error");
      return;
    }
    const btn = form.querySelector(".reaction");
    const count = form.querySelector(".like-count");

    if (data.liked) {
      btn.classList.add("is-liked");
    } else {
      btn.classList.remove("is-liked");
    }
    if (data.likes_count == 0) {
      count.textContent = `Like`;
    } else if (data.likes_count == 1) {
      count.textContent = `${data.likes_count} like`;
    } else {
      count.textContent = `${data.likes_count} likes`;
    }
  }

  //  Save Form Logic
  if (form.classList.contains("save-form")) {
    const res = await fetch(form.action, {
      method: "POST",
      headers: {
        "X-CSRFToken": form.querySelector("[name=csrfmiddlewaretoken]").value,
      },
    });
    const save_data = await res.json();
    if (save_data.login_required) {
      window.location.href = save_data.login_url;
      return;
    }

    if (!save_data.success) {
      showToast(save_data.message, "error");
      return;
    }
    const save_btn = form.querySelector(".save-btn");
    if (save_data.saved) {
      showToast(save_data.msg);
      save_btn.innerHTML = `<i class="fa-solid fa-bookmark"></i> Unsave`;
    } else {
      showToast(save_data.msg);
      save_btn.innerHTML = `<i class="fa-regular fa-bookmark"></i> Save`;
    }
  }


  // Comment Like Form Logic
  if (form.classList.contains("comment-like-form")){
    const response = await fetch(form.action, {
      method: "POST",
      headers: {
        "X-CSRFToken":form.querySelector("[name=csrfmiddlewaretoken]").value,
      }
    })
    const data = await response.json();
    if (data.login_required) {
      window.location.href = data.login_url;
      return;
    }

    if (!data.success) {
      showToast(data.message, "error");
      return;
    }

    const btn = form.querySelector(".reaction");
    const count = form.querySelector(".like-count");

    if (data.liked){
      btn.classList.add("is-liked");

    }
    else {
      btn.classList.remove("is-liked");
    }
    if (data.likes_count >0){
      count.textContent = `${data.likes_count}`;
    } else {
      count.textContent = '';
    }
  }

  // Comment Form Logic
  if (form.classList.contains("comment-form")) {
    const input = form.querySelector(".comment-composer__input");
    const text = input.value.trim();

    if (!text) return;

    try {
      const response = await fetch(form.action, {
        method: "POST",
        headers: {
          "X-CSRFToken": form.querySelector("[name=csrfmiddlewaretoken]").value,
        },
        body: new FormData(form),
      });

      const data = await response.json();

      if (data.login_required) {
        window.location.href = data.login_url;
        return;
      }

      if (!response.ok || !data.success) {
        showToast(data.error || "Comment could not be submitted.", "error");
        return;
      }

      // The comment list can appear before the composer (posts and detail views).
      const list = form.closest(".post__comments, #comments")
        ?.querySelector(".comment-list");

      if (!list) {
        return;
      }

      list.prepend(document.createRange().createContextualFragment(data.html));
      refreshLucideIcons();

      input.value = "";
    } catch (error) {
      console.error("Comment submission failed:", error);
      showToast("Something went wrong. Please try again.", "error");
    }
  }



  // Reply Form Logic

  if (form.classList.contains("reply-form")) {

    const input = form.querySelector(".comment-composer__input");
    const text = input.value.trim();

    if (!text) return;

    try {
      const response = await fetch(form.action, {
        method: "POST",
        headers: {
          "X-CSRFToken": form.querySelector("[name=csrfmiddlewaretoken]").value,
        },
        body: new FormData(form),
      });

      const data = await response.json();

      if (data.login_required) {
        window.location.href = data.login_url;
        return;
      }

      if (!response.ok || !data.success) {
        showToast(data.error || "Comment could not be submitted.", "error");
        return;
      }

      const body = form.closest(".comment__body");
      const list = body?.querySelector(":scope > .comment__replies");
      if (!body || !list) {
        return;
      }

      list.prepend(document.createRange().createContextualFragment(data.html));
      refreshLucideIcons();
      list.classList.remove("is-empty", "is-collapsed");

      let toggle = body.querySelector(":scope > .comment__toggle-replies");
      if (!toggle) {
        toggle = document.createElement("button");
        toggle.type = "button";
        toggle.className = "comment__toggle-replies";
        toggle.addEventListener("click", () => toggleReplies(toggle));
        body.insertBefore(toggle, list);
      }

      const replyCount = Number(toggle.dataset.count || 0) + 1;
      toggle.dataset.count = replyCount;
      toggle.textContent = `Hide replies`;

      input.value = "";
      form.hidden = true;
    } catch (error) {
      console.error("Comment submission failed:", error);
      showToast("Something went wrong. Please try again.", "error");
    }
  }

  // Comment/Reply Edit Logic
  if (form.classList.contains("comment__edit-form")){
    const input = form.querySelector(".comment-composer__input");
    const text = input.value.trim();
     
    if (!text) return

    try {
      const response = await fetch(form.action, {
        method: "POST",
        headers : {
          "X-CSRFToken" : form.querySelector("[name=csrfmiddlewaretoken]").value,
        },
        body : new FormData(form),
      });

      const data = await response.json();

      if (!response.ok || !data.success){
        showToast(data.error || "Comment could not be editted,", "error");
        return;
      }

      const oldComment = form.closest(".comment");
      if (!oldComment) {
        console.error("Old comment not found");
        return;
      }

      const newComment = document.createRange().createContextualFragment(data.html);
      oldComment.replaceWith(newComment);
      refreshLucideIcons();

    }
    catch (error){
      console.error("something went wrong")
      showToast("Something went wrong. Please try again.", "error")
    }
  }

});

// Timestamp formatting for comments
function formatCommentTime(timestamp) {
  const createdAt = new Date(timestamp);
  const now = new Date();

  const diffMs = now - createdAt;
  const diffHours = diffMs / (1000 * 60 * 60);
  const diffDays = Math.floor(diffHours / 24);

  if (Number.isNaN(createdAt.getTime()) || diffMs < 0) {
    return "";
  }

  if (diffHours < 24) {
    return createdAt.toLocaleTimeString("en-US", {
      hour: "numeric",
      minute: "2-digit",
      hour12: true,
    });
  }

  if (diffDays <= 7) {
    return `${diffDays}d`;
  }

  return createdAt.toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
  });
}

/* ---------- Opening Comment Section ---------- */
function toggleComments(btn) {
  const post = btn.closest(".post");
  if (!post) return;
  const panel = post.querySelector(".post__comments");
  if (!panel) return;

  panel.classList.toggle("is-open");

  if (panel.classList.contains("is-open")) {
    const input = panel.querySelector(".comment-composer__input");
    if (input) input.focus();
  }
}

// Reply System
function toggleReplyBox(btn) {
  const body = btn.closest(".comment__body");

  if (!body) return;

  const form = body.querySelector(".reply-form");

  if (!form) return;
  form.hidden = !form.hidden;
  if (!form.hidden) {
    const input = form.querySelector("input");
    input.focus();
  }
}

// "View 2 replies" / "Hide replies"
function toggleReplies(btn) {
  const replies = btn.parentElement.querySelector(":scope > .comment__replies");
  if (!replies) return;
  const collapsed = replies.classList.toggle("is-collapsed");
  btn.textContent = collapsed
    ? `View ${btn.dataset.count} replies`
    : "Hide replies";
}



/* -------------Messaging System----------------*/ 
function scrollChatToBottom() {
  const box = document.getElementById('chat_messages');
  if (!box) return;
  box.scrollTop = box.scrollHeight;
}

function scrollChatOnLoad() {
  const box = document.getElementById('chat_messages');
  if (!box) return;

  scrollChatToBottom();

  box.querySelectorAll('img').forEach((img) => {
    if (!img.complete) {
      img.addEventListener('load', scrollChatToBottom, { once: true });
    }
  });


document.addEventListener('DOMContentLoaded', scrollChatOnLoad);
window.addEventListener('load', scrollChatOnLoad);
}
/* ---------- HTMX chat ---------- */
document.body.addEventListener('htmx:afterSettle', (e) => {
  if (e.detail.target && e.detail.target.id === 'chat_messages') {
    scrollChatToBottom();
    if (typeof lucide !== 'undefined') lucide.createIcons();
  }
});