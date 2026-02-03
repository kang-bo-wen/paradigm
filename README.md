# Paradigm 社交网站

**Motto:** "Pathless is the way."

## 项目简介

Paradigm是一个创新的社交网络平台，旨在解构传统社交网络中僵化的圈层结构，重塑一种动态、有机且高度可塑的社群生态。

### 核心特性

- **统一身份系统**：用户只有一个核心身份，所有社群互动都是这一身份在不同维度的投影
- **全局好友关系**：好友关系跨越社群壁垒，持续生长
- **高度可定制的社群**：创建者可以完全自定义社群的运作机制
- **智能帖子排序**：基于自定义反馈、浏览量和时间因子的智能排序算法

## 技术栈

- **后端框架**：Django 4.2
- **数据库**：SQLite (开发环境)
- **前端**：Bootstrap 5 + Crispy Forms
- **Python版本**：3.11+

## 项目结构

```
paradigm/
├── accounts/           # 用户认证和个人资料
├── friends/            # 好友系统和私信
├── communities/        # 社群管理
├── posts/              # 帖子和反馈系统
├── templates/          # HTML模板
├── static/             # 静态文件 (CSS, JS, 图片)
├── media/              # 用户上传的文件
└── paradigm_project/   # 项目配置
```

## 数据模型

### 用户模型 (accounts.User)
- 扩展Django默认用户模型
- 包含头像、个人简介、标签、主题偏好等字段

### 好友系统 (friends)
- **FriendRequest**: 好友申请
- **Friendship**: 好友关系
- **PrivateMessage**: 私信

### 社群系统 (communities)
- **Community**: 社群基本信息和配置
- **CommunityMembership**: 社群成员关系
- **CommunityJoinRequest**: 社群加入申请
- **FeedbackType**: 自定义反馈类型

### 帖子系统 (posts)
- **Post**: 帖子内容
- **PostFeedback**: 帖子反馈
- **Discussion**: 社群讨论/公告

## 安装和运行

### 1. 克隆项目

```bash
cd paradigm
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 运行数据库迁移

```bash
python manage.py migrate
```

### 4. 创建超级用户

```bash
python manage.py createsuperuser
```

### 5. 运行开发服务器

```bash
python manage.py runserver
```

访问 http://127.0.0.1:8000/ 查看网站
访问 http://127.0.0.1:8000/admin/ 访问管理后台

## 功能模块

### 1. 用户系统
- 用户注册和登录
- 个人资料管理
- 主题切换（浅色/深色）

### 2. 好友系统
- 搜索用户（通过邮箱或用户名）
- 发送好友申请
- 管理好友关系
- 私信功能

### 3. 社群系统
- 创建社群（公开/私密）
- 自定义社群配置：
  - 帖子类型限定
  - 自定义反馈标签和权重
  - 浏览量权重设置
  - 时间因子权重设置
  - 讨论权限控制
- 发现和加入社群
- 社群管理（管理员功能）

### 4. 帖子系统
- 发布帖子（文本/图文/视频）
- 智能排序算法
- 自定义反馈系统
- 浏览量统计

### 5. 讨论系统
- 社群讨论区
- 公告功能

## 开发计划

当前项目已完成：
- ✅ 数据库模型设计
- ✅ Django Admin配置
- ✅ 项目基础架构

待开发功能：
- ⏳ 用户认证视图和模板
- ⏳ 好友系统前端界面
- ⏳ 社群创建和管理界面
- ⏳ 帖子发布和展示界面
- ⏳ 私信功能
- ⏳ 响应式设计
- ⏳ API接口

## 贡献指南

欢迎提交Issue和Pull Request！

## 许可证

MIT License

## 联系方式

如有问题，请通过GitHub Issues联系我们。
