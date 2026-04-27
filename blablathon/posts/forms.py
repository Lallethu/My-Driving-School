from django import forms
from .models import Post

class PostForm(forms.Form):
    title = forms.CharField(max_length=75)
    body = forms.CharField(widget=forms.Textarea)
    banner = forms.ImageField()
    slug = forms.SlugField(max_length=200)

    def save(self):
        post = Post(
            title=self.cleaned_data["title"],
            body=self.cleaned_data["body"],
            banner=self.cleaned_data["banner"],
            slug=self.cleaned_data["slug"],
        )
        post.save()
        return post