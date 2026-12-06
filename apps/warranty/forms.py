from django import forms

from .models import Review, WarrantyClaim


class ClaimForm(forms.ModelForm):
    class Meta:
        model = WarrantyClaim
        fields = ("description",)
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class ClaimResponseForm(forms.ModelForm):
    class Meta:
        model = WarrantyClaim
        fields = ("status", "response")
        widgets = {"response": forms.Textarea(attrs={"rows": 2})}


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ("rating", "comment")
        widgets = {"rating": forms.RadioSelect, "comment": forms.Textarea(attrs={"rows": 3})}
