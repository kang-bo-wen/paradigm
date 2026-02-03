from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import FriendRequest, Friendship, PrivateMessage
from .forms import PrivateMessageForm
from accounts.models import User


@login_required
def search_users(request):
    """搜索用户"""
    query = request.GET.get('q', '')
    results = []

    if query:
        results = User.objects.filter(
            Q(username__icontains=query) | Q(email__icontains=query)
        ).exclude(id=request.user.id)[:20]

    # 获取已发送的好友请求
    sent_requests = FriendRequest.objects.filter(
        from_user=request.user,
        status='pending'
    ).values_list('to_user_id', flat=True)

    # 获取已有的好友（查询user1或user2）
    friendships = Friendship.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    )
    friendship_ids = set()
    for f in friendships:
        if f.user1 == request.user:
            friendship_ids.add(f.user2.id)
        else:
            friendship_ids.add(f.user1.id)

    context = {
        'query': query,
        'results': results,
        'sent_requests': list(sent_requests),
        'friendships': list(friendship_ids),
    }
    return render(request, 'friends/search.html', context)


@login_required
def send_friend_request(request, user_id):
    """发送好友请求"""
    to_user = get_object_or_404(User, id=user_id)

    if to_user == request.user:
        messages.error(request, '不能添加自己为好友')
        return redirect('dashboard')

    # 检查是否已经是好友
    if Friendship.objects.filter(Q(user1=request.user, user2=to_user) | Q(user1=to_user, user2=request.user)).exists():
        messages.info(request, '你们已经是好友了')
        return redirect('dashboard')

    # 检查是否已经发送过请求
    existing_request = FriendRequest.objects.filter(
        from_user=request.user,
        to_user=to_user,
        status='pending'
    ).first()

    if existing_request:
        messages.info(request, '你已经发送过好友请求了')
        return redirect('dashboard')

    if request.method == 'POST':
        message = request.POST.get('message', '')
        FriendRequest.objects.create(
            from_user=request.user,
            to_user=to_user,
            message=message
        )
        messages.success(request, f'已向 {to_user.username} 发送好友请求')
        return redirect('dashboard')

    return render(request, 'friends/send_request.html', {'to_user': to_user})


@login_required
def accept_friend_request(request, request_id):
    """接受好友请求"""
    friend_request = get_object_or_404(FriendRequest, id=request_id, to_user=request.user)

    if friend_request.status != 'pending':
        messages.info(request, '该请求已处理')
        return redirect('dashboard')

    # 更新请求状态
    friend_request.status = 'accepted'
    friend_request.save()

    # 创建好友关系（只需要一条记录）
    Friendship.objects.get_or_create(
        user1=min(request.user, friend_request.from_user, key=lambda u: u.id),
        user2=max(request.user, friend_request.from_user, key=lambda u: u.id)
    )

    messages.success(request, f'你和 {friend_request.from_user.username} 已成为好友')
    return redirect('dashboard')


@login_required
def reject_friend_request(request, request_id):
    """拒绝好友请求"""
    friend_request = get_object_or_404(FriendRequest, id=request_id, to_user=request.user)

    if friend_request.status != 'pending':
        messages.info(request, '该请求已处理')
        return redirect('dashboard')

    friend_request.status = 'rejected'
    friend_request.save()

    messages.info(request, f'已拒绝 {friend_request.from_user.username} 的好友请求')
    return redirect('dashboard')


@login_required
def friend_requests(request):
    """好友请求列表"""
    received_requests = FriendRequest.objects.filter(
        to_user=request.user,
        status='pending'
    ).select_related('from_user').order_by('-created_at')

    sent_requests = FriendRequest.objects.filter(
        from_user=request.user,
        status='pending'
    ).select_related('to_user').order_by('-created_at')

    context = {
        'received_requests': received_requests,
        'sent_requests': sent_requests,
    }
    return render(request, 'friends/requests.html', context)


@login_required
def friends_list(request):
    """好友列表"""
    friendships = Friendship.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    ).select_related('user1', 'user2')

    friends_data = []
    for f in friendships:
        friend = f.user2 if f.user1 == request.user else f.user1

        # 计算未读消息数
        unread_count = PrivateMessage.objects.filter(
            sender=friend,
            receiver=request.user,
            is_read=False,
            deleted_by_receiver=False
        ).count()

        friends_data.append({
            'user': friend,
            'unread_count': unread_count,
        })

    # 按未读消息数排序（有未读消息的好友置顶）
    friends_data.sort(key=lambda x: x['unread_count'], reverse=True)

    context = {
        'friends_data': friends_data,
    }
    return render(request, 'friends/list.html', context)


@login_required
def remove_friend(request, user_id):
    """删除好友"""
    friend = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        # 删除好友关系
        Friendship.objects.filter(
            Q(user1=request.user, user2=friend) | Q(user1=friend, user2=request.user)
        ).delete()

        messages.success(request, f'已删除好友 {friend.username}')
        return redirect('dashboard')

    return render(request, 'friends/remove_confirm.html', {'friend': friend})


@login_required
def messages_list(request):
    """私信列表"""
    # 获取所有与当前用户相关的私信
    messages_sent = PrivateMessage.objects.filter(sender=request.user).values_list('receiver_id', flat=True)
    messages_received = PrivateMessage.objects.filter(receiver=request.user).values_list('sender_id', flat=True)

    # 合并并去重
    user_ids = set(list(messages_sent) + list(messages_received))

    # 获取用户信息和最后一条消息
    conversations = []
    for user_id in user_ids:
        user = User.objects.get(id=user_id)
        last_message = PrivateMessage.objects.filter(
            Q(sender=request.user, receiver=user) | Q(sender=user, receiver=request.user)
        ).order_by('-created_at').first()

        # 未读消息数
        unread_count = PrivateMessage.objects.filter(
            sender=user,
            receiver=request.user,
            is_read=False
        ).count()

        conversations.append({
            'user': user,
            'last_message': last_message,
            'unread_count': unread_count,
        })

    # 按最后消息时间排序
    conversations.sort(key=lambda x: x['last_message'].created_at if x['last_message'] else None, reverse=True)

    context = {
        'conversations': conversations,
    }
    return render(request, 'friends/messages_list.html', context)


@login_required
def conversation(request, user_id):
    """与某个用户的对话"""
    other_user = get_object_or_404(User, id=user_id)

    # 获取对话消息（排除当前用户已删除的）
    messages_list = PrivateMessage.objects.filter(
        Q(sender=request.user, receiver=other_user) | Q(sender=other_user, receiver=request.user)
    ).order_by('created_at')

    # 过滤掉当前用户已删除的消息
    filtered_messages = []
    for msg in messages_list:
        # 如果当前用户是发送者，检查deleted_by_sender
        if msg.sender == request.user and msg.deleted_by_sender:
            continue
        # 如果当前用户是接收者，检查deleted_by_receiver
        if msg.receiver == request.user and msg.deleted_by_receiver:
            continue
        filtered_messages.append(msg)

    # 标记对方发来的消息为已读
    PrivateMessage.objects.filter(
        sender=other_user,
        receiver=request.user,
        is_read=False
    ).update(is_read=True)

    context = {
        'other_user': other_user,
        'messages': filtered_messages,
    }
    return render(request, 'friends/conversation.html', context)


@login_required
def send_message(request, user_id):
    """发送私信"""
    receiver = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        image = request.FILES.get('image')

        # 至少需要内容或图片之一
        if content or image:
            message = PrivateMessage.objects.create(
                sender=request.user,
                receiver=receiver,
                content=content,
                image=image
            )

        return redirect('friends:conversation', user_id=user_id)

    return render(request, 'friends/send_message.html', {'receiver': receiver})


@login_required
def delete_message(request, message_id):
    """删除消息"""
    message = get_object_or_404(PrivateMessage, id=message_id)

    # 发送者和接收者都可以删除（只对自己生效）
    if message.sender != request.user and message.receiver != request.user:
        return redirect('dashboard')

    if request.method == 'POST':
        # 根据当前用户设置相应的删除字段
        if message.sender == request.user:
            message.deleted_by_sender = True
        else:
            message.deleted_by_receiver = True
        message.save()

    # 返回到对话页面
    other_user_id = message.receiver.id if message.sender == request.user else message.sender.id
    return redirect('friends:conversation', user_id=other_user_id)


@login_required
def recall_message(request, message_id):
    """撤回消息"""
    message = get_object_or_404(PrivateMessage, id=message_id)

    # 只有发送者可以撤回
    if message.sender != request.user:
        return redirect('friends:conversation', user_id=message.receiver.id)

    # 检查是否在时间限制内
    if not message.can_recall():
        return redirect('friends:conversation', user_id=message.receiver.id)

    if request.method == 'POST':
        message.is_recalled = True
        message.save()

    # 返回到对话页面
    other_user_id = message.receiver.id if message.sender == request.user else message.sender.id
    return redirect('friends:conversation', user_id=other_user_id)
