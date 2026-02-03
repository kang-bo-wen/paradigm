# Paradigm 快速使用指南

## 环境配置完成 ✅

你的开发环境已经配置完成：
- **Python版本**：3.11.9
- **Django版本**：4.2.27
- **虚拟环境**：已创建并配置

## 使用方法

### 方法1：使用启动脚本（推荐）

直接双击或运行 `start.bat`：
```bash
start.bat
```

这个脚本会自动：
1. 激活虚拟环境
2. 检查数据库（如果不存在会创建）
3. 检查项目配置
4. 启动开发服务器

### 方法2：手动操作

#### 1. 激活虚拟环境

在PowerShell中：
```powershell
.\venv\Scripts\Activate.ps1
```

在CMD中：
```cmd
venv\Scripts\activate.bat
```

#### 2. 运行Django命令

激活虚拟环境后，可以使用以下命令：

```bash
# 创建超级用户（首次使用）
python manage.py createsuperuser

# 启动开发服务器
python manage.py runserver

# 运行数据库迁移
python manage.py migrate

# 创建新的迁移文件
python manage.py makemigrations

# 检查项目
python manage.py check
```

## 访问网站

启动服务器后，访问：
- **主站**：http://127.0.0.1:8000/
- **管理后台**：http://127.0.0.1:8000/admin/

## 常见问题

### Q: 如何退出虚拟环境？
```bash
deactivate
```

### Q: 如何重新创建虚拟环境？
```bash
# 删除旧环境
rm -rf venv

# 创建新环境
python -m venv venv

# 安装依赖
.\venv\Scripts\pip install -r requirements.txt
```

### Q: PowerShell提示无法运行脚本？
如果遇到"无法加载文件，因为在此系统上禁止运行脚本"的错误，运行：
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Q: 如何停止开发服务器？
按 `Ctrl + C`

## 下一步

1. **创建超级用户**（如果还没创建）：
   ```bash
   python manage.py createsuperuser
   ```

2. **启动服务器**：
   ```bash
   python manage.py runserver
   ```

3. **访问Admin后台**：
   - 打开 http://127.0.0.1:8000/admin/
   - 使用超级用户账号登录
   - 可以在后台管理所有数据

## 开发建议

当前项目已完成基础架构，接下来可以开发：
- 用户认证界面（登录、注册）
- 用户主页
- 好友系统界面
- 社群系统界面
- 帖子系统界面

详细开发指南请查看 [DEVELOPMENT.md](DEVELOPMENT.md)
