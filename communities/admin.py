from django.contrib import admin
from .models import Community, CommunityMembership, CommunityJoinRequest, FeedbackType


class FeedbackTypeInline(admin.TabularInline):
    """反馈类型内联编辑"""
    model = FeedbackType
    extra = 1


@admin.register(Community)
class CommunityAdmin(admin.ModelAdmin):
    """社群管理"""
    list_display = ['name', 'creator', 'visibility', 'post_type', 'created_at']
    list_filter = ['visibility', 'post_type', 'discussion_permission', 'created_at']
    search_fields = ['name', 'description', 'tags', 'creator__username']
    ordering = ['-created_at']
    readonly_fields = ['secret_key', 'created_at', 'updated_at']
    filter_horizontal = ['admins']
    inlines = [FeedbackTypeInline]

    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'avatar', 'description', 'tags', 'visibility', 'secret_key')
        }),
        ('帖子设置', {
            'fields': ('post_type', 'view_weight', 'time_weight')
        }),
        ('讨论设置', {
            'fields': ('discussion_permission', 'discussion_enabled')
        }),
        ('管理', {
            'fields': ('creator', 'admins')
        }),
        ('时间信息', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(CommunityMembership)
class CommunityMembershipAdmin(admin.ModelAdmin):
    """社群成员管理"""
    list_display = ['user', 'community', 'joined_at']
    list_filter = ['joined_at']
    search_fields = ['user__username', 'community__name']
    ordering = ['-joined_at']
    readonly_fields = ['joined_at']


@admin.register(CommunityJoinRequest)
class CommunityJoinRequestAdmin(admin.ModelAdmin):
    """社群加入申请管理"""
    list_display = ['user', 'community', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['user__username', 'community__name']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(FeedbackType)
class FeedbackTypeAdmin(admin.ModelAdmin):
    """反馈类型管理"""
    list_display = ['community', 'name', 'icon', 'weight', 'created_at']
    list_filter = ['community', 'created_at']
    search_fields = ['community__name', 'name']
    ordering = ['community', 'id']
    readonly_fields = ['created_at']
