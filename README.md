# 🌐 Edit Hosts - 远程 Hosts 文件管理系统

一个基于 Flask 的现代化 Web 应用，用于管理远程 SSH 主机的 hosts 文件。

![Flask](https://img.shields.io/badge/Flask-3.1.2-green)
![Docker](https://img.shields.io/badge/Docker-Ready-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## ✨ 特性

- 🎨 **现代化 UI**: Glassmorphism 设计风格，渐变背景动画
- 📱 **完全响应式**: 完美适配手机、平板、桌面设备
- 🔐 **SSH 连接管理**: 安全地存储和管理多个 SSH 连接
- 📝 **在线编辑**: 直接在浏览器中编辑远程 hosts 文件
- 🚀 **快速部署**: 使用 Docker Compose 一键部署
- 📊 **实时统计**: 显示文件行数、有效记录、注释等统计信息

## 🖼️ 截图

![Edit Hosts 界面截图](https://laaa.site/upload/%E6%88%AA%E5%B1%8F2026-01-02%20%E4%B8%8B%E5%8D%886.50.21.png)

**主要功能展示：**
- 现代化仪表板界面
- 侧边栏导航
- 实时 hosts 文件编辑器
- 响应式设计

## 📦 快速开始

### 前置要求

- Docker 和 Docker Compose
- SSH 访问权限

### 一键部署

```bash
# 克隆项目
git clone <your-repo-url>
cd edit-hosts

# 使用自动部署脚本（推荐）
chmod +x deploy.sh
./deploy.sh user@your-server-ip
```

### 手动部署

```bash
# 1. 配置环境变量
cp .env.example .env
nano .env  # 修改 SECRET_KEY

# 2. 构建并启动
docker-compose build
docker-compose up -d

# 3. 访问应用
# http://your-server-ip:5000
```

详细部署指南请查看 [QUICKSTART.md](./QUICKSTART.md) 或 [DEPLOYMENT.md](./DEPLOYMENT.md)

## 🛠️ 技术栈

- **后端**: Flask 3.1.2 + SQLAlchemy
- **前端**: Tailwind CSS + Vanilla JavaScript
- **数据库**: SQLite
- **SSH**: Paramiko
- **部署**: Docker + Docker Compose
- **服务器**: Gunicorn (生产环境)

## 📁 项目结构

```
edit-hosts/
├── app.py                  # Flask 主应用
├── Dockerfile              # Docker 镜像配置
├── docker-compose.yml      # Docker Compose 配置
├── requirements.txt        # Python 依赖
├── .dockerignore          # Docker 忽略文件
├── .env.example           # 环境变量模板
├── deploy.sh              # 自动部署脚本
├── update.sh              # 自动更新脚本
├── templates/             # HTML 模板
│   ├── index.html         # 主页（仪表板）
│   └── hosts_view.html    # Hosts 编辑器
├── instance/              # 数据库目录（自动创建）
└── logs/                  # 日志目录（自动创建）
```

## 🚀 使用方法

### 1. 添加 SSH 连接

在主页填写以下信息：
- 主机地址（IP 或域名）
- 用户名
- 密码
- 端口（默认 22）
- 路由器类型（可选）

### 2. 查看 Hosts 文件

点击"查看 Hosts"按钮查看远程主机的 hosts 文件。

### 3. 编辑 Hosts 文件

直接在编辑器中修改，然后点击"保存修改"。

### 4. 快速添加记录

在连接卡片中输入新的 hosts 记录，点击"添加"按钮。

## 🔄 更新应用

```bash
# 使用自动更新脚本
chmod +x update.sh
./update.sh user@your-server-ip
```

或手动更新：

```bash
git pull
docker-compose down
docker-compose build
docker-compose up -d
```

## 🛡️ 安全建议

1. **修改 SECRET_KEY**: 务必修改 `.env` 文件中的密钥
   ```bash
   python3 -c "import secrets; print(secrets.token_hex(32))"
   ```

2. **配置防火墙**: 只开放必要的端口
   ```bash
   sudo ufw allow 5000
   ```

3. **使用 HTTPS**: 生产环境建议配置 Nginx + SSL

4. **定期备份**: 备份 `instance/` 目录

## 📊 常用命令

```bash
# 查看日志
docker-compose logs -f

# 重启服务
docker-compose restart

# 停止服务
docker-compose down

# 查看状态
docker-compose ps

# 进入容器
docker-compose exec web bash
```

## ❓ 故障排查

### 容器无法启动

```bash
# 查看详细日志
docker-compose logs web

# 检查端口占用
sudo netstat -tlnp | grep 5000
```

### 数据库错误

```bash
# 检查权限
ls -la instance/

# 修复权限
chmod -R 755 instance/
```

更多问题请查看 [DEPLOYMENT.md](./DEPLOYMENT.md) 的故障排查章节。

## 📝 文档

- [QUICKSTART.md](./QUICKSTART.md) - 快速开始指南
- [DEPLOYMENT.md](./DEPLOYMENT.md) - 完整部署文档

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 👨‍💻 作者

**liubin**

- GitHub: [laaacf](https://github.com/laaacf)

## 🙏 致谢

- [Flask](https://flask.palletsprojects.com/)
- [Tailwind CSS](https://tailwindcss.com/)
- [Paramiko](https://www.paramiko.org/)
- [Docker](https://www.docker.com/)

---

**开始使用**: `./deploy.sh user@your-server-ip`

**获取帮助**: 查看 [DEPLOYMENT.md](./DEPLOYMENT.md)
