from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from datetime import timedelta


class Post(models.Model):
    """帖子模型"""
    POST_TYPE_CHOICES = [
        ('text', '纯文本'),
        ('text_image', '图文'),
        ('video', '视频'),
    ]

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posts',
        verbose_name=_('作者')
    )
    community = models.ForeignKey(
        'communities.Community',
        on_delete=models.CASCADE,
        related_name='posts',
        verbose_name=_('社群')
    )
    post_type = models.CharField(_('帖子类型'), max_length=20, choices=POST_TYPE_CHOICES, default='text')
    title = models.CharField(_('标题'), max_length=200, blank=True)
    content = models.TextField(_('内容'))
    images = models.JSONField(_('图片列表'), default=list, blank=True)
    video_url = models.URLField(_('视频链接'), blank=True)
    view_count = models.IntegerField(_('浏览量'), default=0)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('帖子')
        verbose_name_plural = _('帖子')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.author.username} - {self.title or self.content[:30]}'

    def calculate_score(self):
        """计算帖子排序分数"""
        community = self.community

        # 获取所有反馈的加权分数
        feedback_score = 0
        for feedback in self.feedbacks.all():
            feedback_score += feedback.feedback_type.weight

        # 时间因子（越新的帖子分数越高）
        time_diff = timezone.now() - self.created_at
        days_old = time_diff.total_seconds() / 86400
        time_score = 1 / (1 + days_old)  # 随时间衰减

        # 浏览量归一化（假设1000浏览量为满分）
        view_score = min(self.view_count / 1000, 1)

        # 综合分数
        total_score = (
            feedback_score * (1 - community.view_weight - community.time_weight) +
            view_score * community.view_weight +
            time_score * community.time_weight
        )

        return total_score


class PostFeedback(models.Model):
    """帖子反馈模型"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='post_feedbacks',
        verbose_name=_('用户')
    )
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='feedbacks',
        verbose_name=_('帖子')
    )
    feedback_type = models.ForeignKey(
        'communities.FeedbackType',
        on_delete=models.CASCADE,
        related_name='feedbacks',
        verbose_name=_('反馈类型')
    )
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('帖子反馈')
        verbose_name_plural = _('帖子反馈')
        unique_together = ['user', 'post', 'feedback_type']
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.feedback_type.name} - {self.post}'


class Discussion(models.Model):
    """社群讨论/公告模型"""
    community = models.ForeignKey(
        'communities.Community',
        on_delete=models.CASCADE,
        related_name='discussions',
        verbose_name=_('社群')
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='discussions',
        verbose_name=_('作者')
    )
    content = models.TextField(_('内容'))
    is_announcement = models.BooleanField(_('是否为公告'), default=False)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('讨论')
        verbose_name_plural = _('讨论')
        ordering = ['created_at']

    def __str__(self):
        return f'{self.community.name} - {self.author.username}: {self.content[:30]}'
