from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm, LoginForm, ProfileEditForm
from .models import User


def home(request):
    """首页视图"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'home.html')


@login_required
def dashboard(request):
    """用户主页（好友和社群）"""
    from friends.models import FriendRequest, Friendship
    from communities.models import Community
    from django.db.models import Q

    # 获取好友申请
    friend_requests = FriendRequest.objects.filter(
        to_user=request.user,
        status='pending'
    ).select_related('from_user')

    # 获取好友列表（需要查询user1或user2）
    friendships = Friendship.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    ).select_related('user1', 'user2')

    # 提取好友用户对象
    friends = []
    for friendship in friendships:
        if friendship.user1 == request.user:
            friends.append(friendship.user2)
        else:
            friends.append(friendship.user1)

    # 获取我的社群
    my_communities = request.user.joined_communities.all()

    context = {
        'friend_requests': friend_requests,
        'friends': friends,
        'my_communities': my_communities,
    }
    return render(request, 'accounts/dashboard.html', context)


def register_view(request):
    """用户注册视图"""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """用户登录视图"""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    """用户登出视图"""
    logout(request)
    return redirect('home')


def profile_view(request, user_id):
    """用户资料查看视图"""
    from friends.models import PrivateMessage, Friendship
    from django.db.models import Q, Count
    from collections import Counter
    import jieba
    from datetime import timedelta
    from django.utils import timezone

    user = get_object_or_404(User, id=user_id)

    # 检查是否是好友关系
    is_friend = False
    if request.user.is_authenticated and request.user != user:
        is_friend = Friendship.objects.filter(
            Q(user1=request.user, user2=user) | Q(user1=user, user2=request.user)
        ).exists()

    # 如果是好友，计算互动数据
    interaction_data = None
    if is_friend:
        # 获取所有私信
        messages = PrivateMessage.objects.filter(
            Q(sender=request.user, receiver=user) | Q(sender=user, receiver=request.user)
        ).order_by('created_at')

        total_messages = messages.count()
        sent_by_me = messages.filter(sender=request.user).count()
        received_from_friend = messages.filter(sender=user).count()

        # 计算不同时间段的互动频率
        # 周数据 (最近7天)
        week_counts = {}
        for i in range(7):
            date = (timezone.now() - timedelta(days=i)).date()
            week_counts[date.strftime('%Y-%m-%d')] = 0

        week_ago = timezone.now() - timedelta(days=7)
        week_messages = messages.filter(created_at__gte=week_ago)
        for msg in week_messages:
            date_key = msg.created_at.strftime('%Y-%m-%d')
            if date_key in week_counts:
                week_counts[date_key] += 1

        # 月数据 (最近30天)
        month_counts = {}
        for i in range(30):
            date = (timezone.now() - timedelta(days=i)).date()
            month_counts[date.strftime('%Y-%m-%d')] = 0

        month_ago = timezone.now() - timedelta(days=30)
        month_messages = messages.filter(created_at__gte=month_ago)
        for msg in month_messages:
            date_key = msg.created_at.strftime('%Y-%m-%d')
            if date_key in month_counts:
                month_counts[date_key] += 1

        # 年数据 (最近12个月，按月聚合)
        year_counts = {}
        for i in range(12):
            date = (timezone.now() - timedelta(days=i*30)).date()
            month_key = date.strftime('%Y-%m')
            year_counts[month_key] = 0

        year_ago = timezone.now() - timedelta(days=365)
        year_messages = messages.filter(created_at__gte=year_ago)
        for msg in year_messages:
            month_key = msg.created_at.strftime('%Y-%m')
            if month_key in year_counts:
                year_counts[month_key] += 1

        # 使用jieba进行中文分词
        all_content = ' '.join([msg.content for msg in messages if msg.content])

        # 使用jieba分词
        words = jieba.lcut(all_content)

        # 过滤：只保留长度>=2的中文词，过滤停用词和标点
        stop_words = {
            '这个', '那个', '什么', '怎么', '可以', '不是', '就是', '知道', '没有',
            '我们', '他们', '你们', '这样', '那样', '这里', '那里', '现在', '已经',
            '还是', '但是', '如果', '因为', '所以', '虽然', '然后', '或者', '而且',
            '不过', '只是', '应该', '可能', '一个', '这些', '那些', '自己', '觉得',
            '感觉', '真的', '还有', '就是', '也是', '都是', '不会', '没什么'
        }

        # 过滤词汇：长度>=2的中文词，且不在停用词中
        filtered_words = [
            w for w in words
            if len(w) >= 2 and w not in stop_words and '\u4e00' <= w[0] <= '\u9fff'
        ]

        word_freq = Counter(filtered_words).most_common(5)

        interaction_data = {
            'total_messages': total_messages,
            'sent_by_me': sent_by_me,
            'received_from_friend': received_from_friend,
            'week_counts': week_counts,
            'month_counts': month_counts,
            'year_counts': year_counts,
            'word_freq': word_freq,
        }

    context = {
        'profile_user': user,
        'is_own_profile': request.user == user,
        'is_friend': is_friend,
        'interaction_data': interaction_data,
        'tags_list': [tag.strip() for tag in user.tags.split(',')] if user.tags else [],
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def edit_profile(request):
    """编辑个人资料视图"""
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, '个人资料已更新')
            return redirect('accounts:profile', user_id=request.user.id)
    else:
        form = ProfileEditForm(instance=request.user)

    return render(request, 'accounts/edit_profile.html', {'form': form})
