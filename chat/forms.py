from django import forms
from django.core.validators import RegexValidator
from .models import ChatMessage

class ChatForm(forms.ModelForm):
    message = forms.CharField(
        validators=[
            RegexValidator(
                regex=r'^[^<>{}]*$',
                message="Pesan tidak boleh mengandung karakter < > { }"
            )
        ],
        widget=forms.Textarea(attrs={
            'placeholder': 'Tulis pesan...',
            'class': 'w-full border rounded p-2 text-sm',
            'rows': 2,
        })
    )

    class Meta:
        model = ChatMessage
        fields = ['message']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['message'].widget.attrs.update({
            'placeholder': 'Tulis pesan...',
            'class': 'w-full border rounded p-2 text-sm',
        })
