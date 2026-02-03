from django import forms
from .models import Community, CommunityJoinRequest, FeedbackType


class CommunityForm(forms.ModelForm):
    class Meta:
        model = Community
        fields = [
            'name', 'avatar', 'description', 'tags', 'visibility',
            'post_type', 'view_weight', 'time_weight',
            'discussion_permission', 'discussion_enabled'
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '社区名称'
            }),
            'avatar': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': '介绍一下这个社区...'
            }),
            'tags': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '标签（用逗号分隔）'
            }),
            'visibility': forms.Select(attrs={
                'class': 'form-select'
            }),
            'post_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'view_weight': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.1',
                'min': '0',
                'max': '1'
            }),
            'time_weight': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.1',
                'min': '0',
                'max': '1'
            }),
            'discussion_permission': forms.Select(attrs={
                'class': 'form-select'
            }),
            'discussion_enabled': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
        labels = {
            'name': '社区名称',
            'avatar': '社区头像',
            'description': '社区介绍',
            'tags': '标签',
            'visibility': '可见性',
            'post_type': '帖子类型限定',
            'view_weight': '浏览量权重',
            'time_weight': '时间因子权重',
            'discussion_permission': '讨论权限',
            'discussion_enabled': '开启讨论'
        }


class JoinCommunityForm(forms.ModelForm):
    secret_key = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '私密社区需要输入秘钥'
        }),
        label='秘钥'
    )

    class Meta:
        model = CommunityJoinRequest
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '申请信息（可选）'
            })
        }
        labels = {
            'message': '申请信息'
        }


class FeedbackTypeForm(forms.ModelForm):
    class Meta:
        model = FeedbackType
        fields = ['name', 'icon', 'weight']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '反馈名称'
            }),
            'icon': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '图标或emoji'
            }),
            'weight': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.1',
                'min': '-1',
                'max': '1'
            })
        }
        labels = {
            'name': '反馈名称',
            'icon': '图标',
            'weight': '权重'
        }
