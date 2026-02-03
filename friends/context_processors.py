from .models import PrivateMessage


def unread_messages_count(request):
    """在所有页面的context中添加未读消息总数"""
    if request.user.is_authenticated:
        count = PrivateMessage.objects.filter(
            receiver=request.user,
            is_read=False,
            deleted_by_receiver=False
        ).count()
        return {'unread_messages_count': count}
    return {'unread_messages_count': 0}
