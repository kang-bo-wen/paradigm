from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """自定义用户模型"""
    email = models.EmailField(_('邮箱地址'), unique=True)
    avatar = models.ImageField(_('头像'), upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(_('个人简介'), max_length=500, blank=True)
    tags = models.CharField(_('标签'), max_length=200, blank=True, help_text='用逗号分隔多个标签')
    theme = models.CharField(
        _('主题'),
        max_length=10,
        choices=[('light', '浅色'), ('dark', '深色')],
        default='light'
    )
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('用户')
        verbose_name_plural = _('用户')
        ordering = ['-created_at']

    def __str__(self):
        return self.username

    def get_tags_list(self):
        """返回标签列表"""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',')]
        return []
