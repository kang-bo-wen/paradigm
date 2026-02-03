from django.contrib import admin
from .models import Post, PostFeedback, Discussion


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """帖子管理"""
    list_display = ['title_or_content', 'author', 'community', 'post_type', 'view_count', 'created_at']
    list_filter = ['post_type', 'community', 'created_at']
    search_fields = ['title', 'content', 'author__username', 'community__name']
    ordering = ['-created_at']
    readonly_fields = ['view_count', 'created_at', 'updated_at']

    def title_or_content(self, obj):
        return obj.title or obj.content[:30]
    title_or_content.short_description = '标题/内容'


@admin.register(PostFeedback)
class PostFeedbackAdmin(admin.ModelAdmin):
    """帖子反馈管理"""
    list_display = ['user', 'post_preview', 'feedback_type', 'created_at']
    list_filter = ['feedback_type', 'created_at']
    search_fields = ['user__username', 'post__title', 'post__content']
    ordering = ['-created_at']
    readonly_fields = ['created_at']

    def post_preview(self, obj):
        return str(obj.post)[:50]
    post_preview.short_description = '帖子'


@admin.register(Discussion)
class DiscussionAdmin(admin.ModelAdmin):
    """讨论管理"""
    list_display = ['community', 'author', 'content_preview', 'is_announcement', 'created_at']
    list_filter = ['is_announcement', 'community', 'created_at']
    search_fields = ['community__name', 'author__username', 'content']
    ordering = ['-created_at']
    readonly_fields = ['created_at']

    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = '内容预览'
