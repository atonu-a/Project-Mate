from django import forms
from django.forms import ModelForm

from .models import GroupMessage


class ChatMessageCreateForm(ModelForm):
    class Meta:
        model = GroupMessage
        fields = ["body"]

        widgets = {
            "body": forms.Textarea(attrs={
                "rows": 1,
                "class": "chat__input",
                "placeholder": "Type a message to your teammate...",
                "aria-label": "Message",
                "autocomplete": "off",
            }),
        }