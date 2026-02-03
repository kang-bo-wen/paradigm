@echo off
echo ========================================
echo Paradigm 社交网站 - 快速启动脚本
echo ========================================
echo.

echo [1/4] 激活虚拟环境...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo 虚拟环境激活失败！
    echo 请确保虚拟环境已创建：python -m venv venv
    pause
    exit /b 1
)
echo 虚拟环境已激活

echo.
echo [2/4] 检查数据库...
if not exist db.sqlite3 (
    echo 数据库不存在，正在创建...
    python manage.py migrate
    echo.
    echo 请创建超级用户：
    python manage.py createsuperuser
) else (
    echo 数据库已存在
)

echo.
echo [3/4] 检查项目配置...
python manage.py check

echo.
echo [4/4] 启动开发服务器...
echo.
echo ========================================
echo 服务器启动成功！
echo 访问 http://127.0.0.1:8000/
echo Admin后台 http://127.0.0.1:8000/admin/
echo 按 Ctrl+C 停止服务器
echo ========================================
echo.

python manage.py runserver
