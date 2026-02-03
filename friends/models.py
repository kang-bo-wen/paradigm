from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class FriendRequest(models.Model):
    """好友申请模型"""
    STATUS_CHOICES = [
        ('pending', '待处理'),
        ('accepted', '已接受'),
        ('rejected', '已拒绝'),
    ]

    from_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_friend_requests',
        verbose_name=_('发送者')
    )
    to_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='received_friend_requests',
        verbose_name=_('接收者')
    )
    message = models.TextField(_('申请信息'), max_length=500, blank=True)
    status = models.CharField(_('状态'), max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('好友申请')
        verbose_name_plural = _('好友申请')
        ordering = ['-created_at']
        unique_together = ['from_user', 'to_user']

    def __str__(self):
        return f'{self.from_user.username} -> {self.to_user.username}'


class Friendship(models.Model):
    """好友关系模型"""
    user1 = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='friendships_as_user1',
        verbose_name=_('用户1')
    )
    user2 = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='friendships_as_user2',
        verbose_name=_('用户2')
    )
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('好友关系')
        verbose_name_plural = _('好友关系')
        ordering = ['-created_at']
        unique_together = ['user1', 'user2']

    def __str__(self):
        return f'{self.user1.username} <-> {self.user2.username}'


class PrivateMessage(models.Model):
    """私信模型"""
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        verbose_name=_('发送者')
    )
    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='received_messages',
        verbose_name=_('接收者')
    )
    content = models.TextField(_('内容'), blank=True)
    image = models.ImageField(_('图片'), upload_to='messages/', blank=True, null=True)
    is_read = models.BooleanField(_('已读'), default=False)
    deleted_by_sender = models.BooleanField(_('发送者已删除'), default=False)
    deleted_by_receiver = models.BooleanField(_('接收者已删除'), default=False)
    is_recalled = models.BooleanField(_('已撤回'), default=False)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('私信')
        verbose_name_plural = _('私信')
        ordering = ['created_at']

    def __str__(self):
        return f'{self.sender.username} -> {self.receiver.username}: {self.content[:20]}'

    def can_recall(self):
        """检查消息是否可以撤回（2分钟内）"""
        from django.utils import timezone
        from datetime import timedelta
        return timezone.now() - self.created_at < timedelta(minutes=2)
