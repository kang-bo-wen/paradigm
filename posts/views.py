from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Post, PostFeedback, Discussion
from .forms import PostForm, DiscussionForm
from communities.models import Community, FeedbackType


def post_list(request, community_id):
    """社群帖子列表"""
    community = get_object_or_404(Community, id=community_id)

    # 检查访问权限
    if community.visibility == 'private':
        if not request.user.is_authenticated or not community.members.filter(id=request.user.id).exists():
            messages.error(request, '无权访问该社群')
            return redirect('communities:list')

    posts = Post.objects.filter(community=community).select_related('author')

    # 智能排序
    posts_with_scores = [(post, post.calculate_score()) for post in posts]
    posts_with_scores.sort(key=lambda x: x[1], reverse=True)
    sorted_posts = [post for post, score in posts_with_scores]

    context = {
        'community': community,
        'posts': sorted_posts,
    }
    return render(request, 'posts/list.html', context)


@login_required
def create_post(request, community_id):
    """创建帖子"""
    community = get_object_or_404(Community, id=community_id)

    # 检查是否是成员
    if not community.members.filter(id=request.user.id).exists():
        messages.error(request, '只有成员可以发帖')
        return redirect('communities:detail', community_id=community.id)

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, community=community)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.community = community

            # 验证帖子类型是否符合社群限制
            if community.post_type != 'all' and post.post_type not in ['text', community.post_type]:
                messages.error(request, f'该社群只允许发布{community.get_post_type_display()}类型的帖子')
                return render(request, 'posts/create.html', {'form': form, 'community': community})

            post.save()
            messages.success(request, '帖子发布成功！')
            return redirect('communities:detail', community_id=community.id)
    else:
        form = PostForm(community=community)

    return render(request, 'posts/create.html', {'form': form, 'community': community})


def post_detail(request, post_id):
    """帖子详情"""
    post = get_object_or_404(Post, id=post_id)

    # 增加浏览量
    post.view_count += 1
    post.save(update_fields=['view_count'])

    # 检查访问权限
    community = post.community
    if community.visibility == 'private':
        if not request.user.is_authenticated or not community.members.filter(id=request.user.id).exists():
            messages.error(request, '无权访问该帖子')
            return redirect('home')

    # 获取用户的反馈
    user_feedbacks = []
    if request.user.is_authenticated:
        user_feedbacks = PostFeedback.objects.filter(
            post=post,
            user=request.user
        ).values_list('feedback_type_id', flat=True)

    # 获取所有反馈统计
    feedback_stats = {}
    for feedback_type in community.feedback_types.all():
        count = PostFeedback.objects.filter(post=post, feedback_type=feedback_type).count()
        feedback_stats[feedback_type.id] = {
            'type': feedback_type,
            'count': count
        }

    context = {
        'post': post,
        'community': community,
        'user_feedbacks': list(user_feedbacks),
        'feedback_stats': feedback_stats,
    }
    return render(request, 'posts/detail.html', context)


@login_required
def edit_post(request, post_id):
    """编辑帖子"""
    post = get_object_or_404(Post, id=post_id)

    # 只有作者可以编辑
    if post.author != request.user:
        messages.error(request, '只有作者可以编辑帖子')
        return redirect('posts:detail', post_id=post.id)

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post, community=post.community)
        if form.is_valid():
            form.save()
            messages.success(request, '帖子已更新')
            return redirect('posts:detail', post_id=post.id)
    else:
        form = PostForm(instance=post, community=post.community)

    return render(request, 'posts/edit.html', {'form': form, 'post': post})


@login_required
def delete_post(request, post_id):
    """删除帖子"""
    post = get_object_or_404(Post, id=post_id)

    # 只有作者或社群管理员可以删除
    is_admin = post.community.admins.filter(id=request.user.id).exists()
    if post.author != request.user and not is_admin:
        messages.error(request, '无权删除该帖子')
        return redirect('posts:detail', post_id=post.id)

    if request.method == 'POST':
        community_id = post.community.id
        post.delete()
        messages.success(request, '帖子已删除')
        return redirect('communities:detail', community_id=community_id)

    return render(request, 'posts/delete_confirm.html', {'post': post})


@login_required
def add_feedback(request, post_id):
    """添加反馈"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    post = get_object_or_404(Post, id=post_id)
    feedback_type_id = request.POST.get('feedback_type_id')

    if not feedback_type_id:
        return JsonResponse({'error': 'Missing feedback_type_id'}, status=400)

    feedback_type = get_object_or_404(FeedbackType, id=feedback_type_id)

    # 检查是否已经给过这个反馈
    existing = PostFeedback.objects.filter(
        user=request.user,
        post=post,
        feedback_type=feedback_type
    ).first()

    if existing:
        # 如果已存在，则删除（取消反馈）
        existing.delete()
        action = 'removed'
    else:
        # 创建新反馈
        PostFeedback.objects.create(
            user=request.user,
            post=post,
            feedback_type=feedback_type
        )
        action = 'added'

    # 返回新的统计数据
    count = PostFeedback.objects.filter(post=post, feedback_type=feedback_type).count()

    return JsonResponse({
        'action': action,
        'count': count
    })


@login_required
def remove_feedback(request, post_id):
    """移除反馈"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    post = get_object_or_404(Post, id=post_id)
    feedback_type_id = request.POST.get('feedback_type_id')

    if not feedback_type_id:
        return JsonResponse({'error': 'Missing feedback_type_id'}, status=400)

    feedback_type = get_object_or_404(FeedbackType, id=feedback_type_id)

    PostFeedback.objects.filter(
        user=request.user,
        post=post,
        feedback_type=feedback_type
    ).delete()

    count = PostFeedback.objects.filter(post=post, feedback_type=feedback_type).count()

    return JsonResponse({
        'action': 'removed',
        'count': count
    })


def discussion_list(request, community_id):
    """讨论列表"""
    community = get_object_or_404(Community, id=community_id)

    # 检查访问权限
    if community.visibility == 'private':
        if not request.user.is_authenticated or not community.members.filter(id=request.user.id).exists():
            messages.error(request, '无权访问该社群')
            return redirect('communities:list')

    discussions = Discussion.objects.filter(community=community).order_by('-is_announcement', '-created_at')

    context = {
        'community': community,
        'discussions': discussions,
    }
    return render(request, 'posts/discussion_list.html', context)


def discussion_detail(request, discussion_id):
    """讨论详情"""
    discussion = get_object_or_404(Discussion, id=discussion_id)

    # 检查访问权限
    community = discussion.community
    if community.visibility == 'private':
        if not request.user.is_authenticated or not community.members.filter(id=request.user.id).exists():
            messages.error(request, '无权访问该讨论')
            return redirect('home')

    context = {
        'discussion': discussion,
        'community': community,
    }
    return render(request, 'posts/discussion_detail.html', context)


@login_required
def create_discussion(request, community_id):
    """创建讨论"""
    community = get_object_or_404(Community, id=community_id)

    # 检查权限
    is_admin = community.admins.filter(id=request.user.id).exists()
    is_member = community.members.filter(id=request.user.id).exists()

    if not is_member:
        messages.error(request, '只有成员可以创建讨论')
        return redirect('communities:detail', community_id=community.id)

    # 检查讨论权限
    if community.discussion_permission == 'admin_controlled':
        if not community.discussion_enabled:
            messages.error(request, '讨论功能已关闭')
            return redirect('communities:detail', community_id=community.id)

    if request.method == 'POST':
        form = DiscussionForm(request.POST)
        if form.is_valid():
            discussion = form.save(commit=False)
            discussion.author = request.user
            discussion.community = community

            # 只有管理员可以发布公告
            if discussion.is_announcement and not is_admin:
                messages.error(request, '只有管理员可以发布公告')
                return render(request, 'posts/create_discussion.html', {'form': form, 'community': community})

            discussion.save()
            messages.success(request, '讨论已发布')
            return redirect('posts:discussion_detail', discussion_id=discussion.id)
    else:
        form = DiscussionForm()

    return render(request, 'posts/create_discussion.html', {'form': form, 'community': community, 'is_admin': is_admin})
