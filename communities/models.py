from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
import secrets


class Community(models.Model):
    """社群模型"""
    VISIBILITY_CHOICES = [
        ('public', '公开'),
        ('private', '私密'),
    ]

    POST_TYPE_CHOICES = [
        ('all', '不限'),
        ('text_image', '图文'),
        ('video', '视频'),
    ]

    DISCUSSION_PERMISSION_CHOICES = [
        ('admin_controlled', '管理员控制'),
        ('always_open', '始终开启'),
    ]

    name = models.CharField(_('社群名称'), max_length=100)
    avatar = models.ImageField(_('社群头像'), upload_to='community_avatars/', blank=True, null=True)
    description = models.TextField(_('社群介绍'), max_length=1000)
    tags = models.CharField(_('社群标签'), max_length=200, blank=True, help_text='用逗号分隔多个标签')
    visibility = models.CharField(_('可见性'), max_length=10, choices=VISIBILITY_CHOICES, default='public')
    secret_key = models.CharField(_('秘钥'), max_length=32, unique=True, blank=True)

    # 帖子设置
    post_type = models.CharField(_('帖子类型限定'), max_length=20, choices=POST_TYPE_CHOICES, default='all')
    view_weight = models.FloatField(_('浏览量权重'), default=0.3, help_text='0-1之间')
    time_weight = models.FloatField(_('时间因子权重'), default=0.3, help_text='0-1之间')

    # 讨论权限
    discussion_permission = models.CharField(
        _('讨论权限'),
        max_length=20,
        choices=DISCUSSION_PERMISSION_CHOICES,
        default='always_open'
    )
    discussion_enabled = models.BooleanField(_('讨论开启'), default=True)

    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_communities',
        verbose_name=_('创建者')
    )
    admins = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='admin_communities',
        verbose_name=_('管理员')
    )
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='CommunityMembership',
        related_name='joined_communities',
        verbose_name=_('成员')
    )

    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('社群')
        verbose_name_plural = _('社群')
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.secret_key:
            self.secret_key = secrets.token_urlsafe(24)
        super().save(*args, **kwargs)

    def get_tags_list(self):
        """返回标签列表"""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',')]
        return []


class CommunityMembership(models.Model):
    """社群成员关系模型"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name=_('用户')
    )
    community = models.ForeignKey(
        Community,
        on_delete=models.CASCADE,
        verbose_name=_('社群')
    )
    joined_at = models.DateTimeField(_('加入时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('社群成员')
        verbose_name_plural = _('社群成员')
        unique_together = ['user', 'community']
        ordering = ['-joined_at']

    def __str__(self):
        return f'{self.user.username} @ {self.community.name}'


class CommunityJoinRequest(models.Model):
    """社群加入申请模型"""
    STATUS_CHOICES = [
        ('pending', '待处理'),
        ('accepted', '已接受'),
        ('rejected', '已拒绝'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='community_join_requests',
        verbose_name=_('申请者')
    )
    community = models.ForeignKey(
        Community,
        on_delete=models.CASCADE,
        related_name='join_requests',
        verbose_name=_('社群')
    )
    message = models.TextField(_('申请信息'), max_length=500, blank=True)
    status = models.CharField(_('状态'), max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('社群加入申请')
        verbose_name_plural = _('社群加入申请')
        ordering = ['-created_at']
        unique_together = ['user', 'community']

    def __str__(self):
        return f'{self.user.username} -> {self.community.name}'


class FeedbackType(models.Model):
    """自定义反馈类型模型"""
    community = models.ForeignKey(
        Community,
        on_delete=models.CASCADE,
        related_name='feedback_types',
        verbose_name=_('社群')
    )
    name = models.CharField(_('反馈名称'), max_length=50)
    icon = models.CharField(_('图标'), max_length=50, help_text='图标代码或emoji')
    weight = models.FloatField(_('权重'), default=0, help_text='-1到1之间')
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('反馈类型')
        verbose_name_plural = _('反馈类型')
        ordering = ['id']

    def __str__(self):
        return f'{self.community.name} - {self.name}'
