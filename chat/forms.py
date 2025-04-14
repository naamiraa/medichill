from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
import re
from .models import ChatMessage

def no_external_links(value):
    if re.search(r'https?://', value):
        raise ValidationError("Pesan tidak boleh mengandung link eksternal.")
def no_html_entities(value):
    if re.search(r'&lt;|&gt;|&amp;|&quot;|&#x27;|&#x2F;', value):
        raise ValidationError("Pesan tidak boleh mengandung karakter HTML encoded.")

class ChatForm(forms.ModelForm):
    message = forms.CharField(
        validators=[
            RegexValidator(
                regex=r'^[^<>{}]*$',
                message="Pesan tidak boleh mengandung karakter < > { }"
            ),
            no_external_links,
            no_html_entities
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
