from django import forms
from .models import Post, Discussion


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['post_type', 'title', 'content', 'video_url']
        widgets = {
            'post_type': forms.Select(attrs={
                'class': 'form-select',
                'id': 'post-type-select'
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '标题（可选）'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': '分享你的想法...'
            }),
            'video_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': '视频链接'
            })
        }
        labels = {
            'post_type': '帖子类型',
            'title': '标题',
            'content': '内容',
            'video_url': '视频链接'
        }

    def __init__(self, *args, **kwargs):
        self.community = kwargs.pop('community', None)
        super().__init__(*args, **kwargs)

        if self.community:
            if self.community.post_type == 'text_image':
                self.fields['post_type'].choices = [
                    ('text', '纯文本'),
                    ('text_image', '图文')
                ]
            elif self.community.post_type == 'video':
                self.fields['post_type'].choices = [
                    ('video', '视频')
                ]


class DiscussionForm(forms.ModelForm):
    class Meta:
        model = Discussion
        fields = ['content', 'is_announcement']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': '讨论内容...'
            }),
            'is_announcement': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
        labels = {
            'content': '内容',
            'is_announcement': '设为公告'
        }
