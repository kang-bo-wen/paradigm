# Paradigm 开发指南

## 快速开始

### 环境要求
- Python 3.11+
- pip

### 初始化项目

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 运行迁移：
```bash
python manage.py migrate
```

3. 创建超级用户：
```bash
python manage.py createsuperuser
```

4. 启动开发服务器：
```bash
python manage.py runserver
```

## 数据库设计说明

### 核心设计理念

1. **统一身份**：使用自定义User模型扩展Django默认用户
2. **全局好友**：Friendship模型独立于社群存在
3. **灵活社群**：Community模型包含丰富的配置选项
4. **智能排序**：Post模型的calculate_score方法实现动态排序

### 关键模型关系

```
User (用户)
├── FriendRequest (好友申请)
├── Friendship (好友关系)
├── PrivateMessage (私信)
├── Community (创建的社群)
├── CommunityMembership (加入的社群)
├── Post (发布的帖子)
└── PostFeedback (帖子反馈)

Community (社群)
├── FeedbackType (反馈类型)
├── Post (帖子)
├── Discussion (讨论)
└── CommunityJoinRequest (加入申请)
```

## 社群配置系统

### 帖子排序算法

帖子的最终分数由三部分组成：

```python
total_score = (
    feedback_score * (1 - view_weight - time_weight) +
    view_score * view_weight +
    time_score * time_weight
)
```

其中：
- `feedback_score`: 所有反馈的权重总和
- `view_score`: 浏览量归一化分数 (0-1)
- `time_score`: 时间衰减分数 (越新越高)
- `view_weight`: 浏览量权重 (0-1)
- `time_weight`: 时间因子权重 (0-1)

### 自定义反馈类型

每个社群可以定义多个反馈类型，每个反馈类型包含：
- 名称：如"赞同"、"反对"、"有趣"等
- 图标：emoji或图标代码
- 权重：-1到1之间，影响帖子排序

## 下一步开发任务

### 1. 用户认证系统
- [ ] 登录页面
- [ ] 注册页面
- [ ] 个人资料编辑页面
- [ ] 密码重置功能

### 2. 好友系统
- [ ] 用户搜索功能
- [ ] 好友申请发送和处理
- [ ] 好友列表展示
- [ ] 私信界面

### 3. 社群系统
- [ ] 社群创建表单
- [ ] 社群发现页面
- [ ] 社群详情页面
- [ ] 社群管理界面

### 4. 帖子系统
- [ ] 帖子发布表单
- [ ] 帖子列表展示
- [ ] 帖子详情页面
- [ ] 反馈交互功能

### 5. 前端优化
- [ ] 响应式设计
- [ ] 主题切换功能
- [ ] 图片上传和预览
- [ ] 实时通知

## 代码规范

### Python代码
- 遵循PEP 8规范
- 使用有意义的变量名
- 添加必要的注释和文档字符串
- 使用类型提示（Type Hints）

### Django最佳实践
- 使用Django ORM而不是原生SQL
- 合理使用缓存
- 注意N+1查询问题
- 使用select_related和prefetch_related优化查询

### 前端代码
- 使用语义化HTML
- CSS类名使用BEM命名规范
- JavaScript使用ES6+语法
- 保持代码模块化

## 测试

### 运行测试
```bash
python manage.py test
```

### 测试覆盖率
```bash
coverage run --source='.' manage.py test
coverage report
```

## 部署

### 生产环境配置

1. 设置环境变量：
```bash
export DEBUG=False
export SECRET_KEY='your-secret-key'
export ALLOWED_HOSTS='your-domain.com'
```

2. 收集静态文件：
```bash
python manage.py collectstatic
```

3. 使用生产级数据库（PostgreSQL推荐）

4. 配置Web服务器（Nginx + Gunicorn推荐）

## 常见问题

### Q: 如何重置数据库？
```bash
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

### Q: 如何添加新的应用？
```bash
python manage.py startapp app_name
```
然后在settings.py的INSTALLED_APPS中添加应用名。

### Q: 如何修改数据模型？
1. 修改models.py
2. 运行 `python manage.py makemigrations`
3. 运行 `python manage.py migrate`

## 资源链接

- [Django官方文档](https://docs.djangoproject.com/)
- [Bootstrap 5文档](https://getbootstrap.com/docs/5.0/)
- [Django Crispy Forms](https://django-crispy-forms.readthedocs.io/)

## 联系和支持

如有问题，请提交GitHub Issue。
