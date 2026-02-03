from django.contrib import admin
from .models import FriendRequest, Friendship, PrivateMessage


@admin.register(FriendRequest)
class FriendRequestAdmin(admin.ModelAdmin):
    """好友申请管理"""
    list_display = ['from_user', 'to_user', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['from_user__username', 'to_user__username']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Friendship)
class FriendshipAdmin(admin.ModelAdmin):
    """好友关系管理"""
    list_display = ['user1', 'user2', 'created_at']
    search_fields = ['user1__username', 'user2__username']
    ordering = ['-created_at']
    readonly_fields = ['created_at']


@admin.register(PrivateMessage)
class PrivateMessageAdmin(admin.ModelAdmin):
    """私信管理"""
    list_display = ['sender', 'receiver', 'content_preview', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['sender__username', 'receiver__username', 'content']
    ordering = ['-created_at']
    readonly_fields = ['created_at']

    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = '内容预览'
