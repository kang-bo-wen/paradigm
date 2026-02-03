from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Community, CommunityMembership, CommunityJoinRequest, FeedbackType
from .forms import CommunityForm, JoinCommunityForm, FeedbackTypeForm


def community_list(request):
    """社群发现页面"""
    query = request.GET.get('q', '')
    tag_filter = request.GET.get('tag', '')

    communities = Community.objects.filter(visibility='public')

    if query:
        communities = communities.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    if tag_filter:
        communities = communities.filter(tags__icontains=tag_filter)

    # 获取所有标签
    all_tags = set()
    for community in Community.objects.filter(visibility='public'):
        all_tags.update(community.get_tags_list())

    context = {
        'communities': communities,
        'all_tags': sorted(all_tags),
        'current_tag': tag_filter,
        'query': query,
    }
    return render(request, 'communities/list.html', context)


@login_required
def my_communities(request):
    """我的社群列表"""
    communities = request.user.joined_communities.all()
    return render(request, 'communities/my_communities.html', {'communities': communities})


@login_required
def create_community(request):
    """创建社群"""
    if request.method == 'POST':
        form = CommunityForm(request.POST, request.FILES)
        if form.is_valid():
            community = form.save(commit=False)
            community.creator = request.user
            community.save()

            # 创建者自动成为成员和管理员
            CommunityMembership.objects.create(user=request.user, community=community)
            community.admins.add(request.user)

            messages.success(request, f'社群 "{community.name}" 创建成功！')
            return redirect('communities:detail', community_id=community.id)
    else:
        form = CommunityForm()

    return render(request, 'communities/create.html', {'form': form})


def community_detail(request, community_id):
    """社群详情页面"""
    community = get_object_or_404(Community, id=community_id)

    # 检查用户是否是成员
    is_member = False
    is_admin = False
    if request.user.is_authenticated:
        is_member = community.members.filter(id=request.user.id).exists()
        is_admin = community.admins.filter(id=request.user.id).exists()

    # 如果不是成员且是私密社群，不允许访问
    if community.visibility == 'private' and not is_member:
        messages.error(request, '这是一个私密社群，需要加入后才能查看')
        return redirect('communities:list')

    # 获取社群帖子
    from posts.models import Post
    posts = Post.objects.filter(community=community).select_related('author')

    # 按照智能排序
    posts_with_scores = [(post, post.calculate_score()) for post in posts]
    posts_with_scores.sort(key=lambda x: x[1], reverse=True)
    sorted_posts = [post for post, score in posts_with_scores]

    # 获取用户在该社群的帖子
    my_posts = []
    if request.user.is_authenticated:
        my_posts = Post.objects.filter(community=community, author=request.user)

    # 获取讨论
    from posts.models import Discussion
    discussions = Discussion.objects.filter(community=community).order_by('-is_announcement', '-created_at')

    # 获取成员
    members = community.members.all()[:20]  # 限制显示数量

    # 获取反馈类型
    feedback_types = community.feedback_types.all()

    context = {
        'community': community,
        'is_member': is_member,
        'is_admin': is_admin,
        'is_creator': request.user == community.creator if request.user.is_authenticated else False,
        'posts': sorted_posts[:20],  # 限制显示数量
        'my_posts': my_posts,
        'discussions': discussions,
        'members': members,
        'feedback_types': feedback_types,
    }
    return render(request, 'communities/detail.html', context)


@login_required
def edit_community(request, community_id):
    """编辑社群"""
    community = get_object_or_404(Community, id=community_id)

    # 只有管理员可以编辑
    if not community.admins.filter(id=request.user.id).exists():
        messages.error(request, '只有管理员可以编辑社群')
        return redirect('communities:detail', community_id=community.id)

    if request.method == 'POST':
        form = CommunityForm(request.POST, request.FILES, instance=community)
        if form.is_valid():
            # 不允许修改某些字段
            form.instance.post_type = community.post_type
            form.save()
            messages.success(request, '社群信息已更新')
            return redirect('communities:detail', community_id=community.id)
    else:
        form = CommunityForm(instance=community)

    return render(request, 'communities/edit.html', {'form': form, 'community': community})


@login_required
def delete_community(request, community_id):
    """删除社群"""
    community = get_object_or_404(Community, id=community_id)

    # 只有创建者可以删除
    if community.creator != request.user:
        messages.error(request, '只有创建者可以删除社群')
        return redirect('communities:detail', community_id=community.id)

    if request.method == 'POST':
        community_name = community.name
        community.delete()
        messages.success(request, f'社群 "{community_name}" 已删除')
        return redirect('dashboard')

    return render(request, 'communities/delete_confirm.html', {'community': community})


@login_required
def join_community(request, community_id):
    """加入社群"""
    community = get_object_or_404(Community, id=community_id)

    # 检查是否已经是成员
    if community.members.filter(id=request.user.id).exists():
        messages.info(request, '你已经是该社群的成员了')
        return redirect('communities:detail', community_id=community.id)

    if request.method == 'POST':
        form = JoinCommunityForm(request.POST)
        if form.is_valid():
            # 如果是私密社群，验证秘钥
            if community.visibility == 'private':
                secret_key = form.cleaned_data.get('secret_key')
                if secret_key != community.secret_key:
                    messages.error(request, '秘钥错误')
                    return render(request, 'communities/join.html', {'form': form, 'community': community})

            # 公开社群直接加入，私密社群验证秘钥后加入
            if community.visibility == 'public':
                # 创建加入申请
                join_request, created = CommunityJoinRequest.objects.get_or_create(
                    user=request.user,
                    community=community,
                    defaults={'message': form.cleaned_data.get('message', '')}
                )
                if created:
                    messages.success(request, '加入申请已发送，等待管理员审核')
                else:
                    messages.info(request, '你已经发送过加入申请了')
            else:
                # 私密社群秘钥正确，直接加入
                CommunityMembership.objects.create(user=request.user, community=community)
                messages.success(request, f'成功加入社群 "{community.name}"')
                return redirect('communities:detail', community_id=community.id)

            return redirect('communities:list')
    else:
        form = JoinCommunityForm()

    return render(request, 'communities/join.html', {'form': form, 'community': community})


@login_required
def leave_community(request, community_id):
    """离开社群"""
    community = get_object_or_404(Community, id=community_id)

    # 创建者不能离开
    if community.creator == request.user:
        messages.error(request, '创建者不能离开社群，如需离开请先删除社群')
        return redirect('communities:detail', community_id=community.id)

    if request.method == 'POST':
        CommunityMembership.objects.filter(user=request.user, community=community).delete()
        community.admins.remove(request.user)
        messages.success(request, f'已离开社群 "{community.name}"')
        return redirect('dashboard')

    return render(request, 'communities/leave_confirm.html', {'community': community})


@login_required
def join_requests(request, community_id):
    """查看加入申请（管理员）"""
    community = get_object_or_404(Community, id=community_id)

    # 只有管理员可以查看
    if not community.admins.filter(id=request.user.id).exists():
        messages.error(request, '只有管理员可以查看加入申请')
        return redirect('communities:detail', community_id=community.id)

    requests = CommunityJoinRequest.objects.filter(
        community=community,
        status='pending'
    ).select_related('user')

    return render(request, 'communities/join_requests.html', {
        'community': community,
        'requests': requests
    })


@login_required
def approve_request(request, community_id, request_id):
    """批准加入申请"""
    community = get_object_or_404(Community, id=community_id)
    join_request = get_object_or_404(CommunityJoinRequest, id=request_id, community=community)

    # 只有管理员可以批准
    if not community.admins.filter(id=request.user.id).exists():
        messages.error(request, '只有管理员可以批准申请')
        return redirect('communities:detail', community_id=community.id)

    join_request.status = 'accepted'
    join_request.save()

    # 添加为成员
    CommunityMembership.objects.get_or_create(user=join_request.user, community=community)

    messages.success(request, f'已批准 {join_request.user.username} 的加入申请')
    return redirect('communities:join_requests', community_id=community.id)


@login_required
def reject_request(request, community_id, request_id):
    """拒绝加入申请"""
    community = get_object_or_404(Community, id=community_id)
    join_request = get_object_or_404(CommunityJoinRequest, id=request_id, community=community)

    # 只有管理员可以拒绝
    if not community.admins.filter(id=request.user.id).exists():
        messages.error(request, '只有管理员可以拒绝申请')
        return redirect('communities:detail', community_id=community.id)

    join_request.status = 'rejected'
    join_request.save()

    messages.info(request, f'已拒绝 {join_request.user.username} 的加入申请')
    return redirect('communities:join_requests', community_id=community.id)


@login_required
def community_members(request, community_id):
    """社群成员列表"""
    community = get_object_or_404(Community, id=community_id)

    # 只有成员可以查看
    if not community.members.filter(id=request.user.id).exists():
        messages.error(request, '只有成员可以查看成员列表')
        return redirect('communities:detail', community_id=community.id)

    members = community.members.all()
    admins = community.admins.all()

    context = {
        'community': community,
        'members': members,
        'admins': admins,
        'is_admin': community.admins.filter(id=request.user.id).exists(),
    }
    return render(request, 'communities/members.html', context)


@login_required
def add_admin(request, community_id, user_id):
    """添加管理员"""
    community = get_object_or_404(Community, id=community_id)

    # 只有创建者可以添加管理员
    if community.creator != request.user:
        messages.error(request, '只有创建者可以添加管理员')
        return redirect('communities:members', community_id=community.id)

    from accounts.models import User
    user = get_object_or_404(User, id=user_id)

    # 检查是否是成员
    if not community.members.filter(id=user.id).exists():
        messages.error(request, '该用户不是社群成员')
        return redirect('communities:members', community_id=community.id)

    community.admins.add(user)
    messages.success(request, f'{user.username} 已成为管理员')
    return redirect('communities:members', community_id=community.id)


@login_required
def remove_admin(request, community_id, user_id):
    """移除管理员"""
    community = get_object_or_404(Community, id=community_id)

    # 只有创建者可以移除管理员
    if community.creator != request.user:
        messages.error(request, '只有创建者可以移除管理员')
        return redirect('communities:members', community_id=community.id)

    from accounts.models import User
    user = get_object_or_404(User, id=user_id)

    # 不能移除创建者
    if user == community.creator:
        messages.error(request, '不能移除创建者的管理员权限')
        return redirect('communities:members', community_id=community.id)

    community.admins.remove(user)
    messages.success(request, f'{user.username} 已被移除管理员')
    return redirect('communities:members', community_id=community.id)
