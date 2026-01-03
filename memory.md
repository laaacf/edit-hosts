# Edit Hosts 项目记忆

## 2025-01-02 - 项目初始化与清理

### 背景
用户在探索学习 Claude Code，edit-hosts 是一个 Flask 项目，用于远程管理路由器的 hosts 文件。

### 项目信息
- **项目路径**: `/Users/liubin/Documents/Claude-Code/edit-hosts/`
- **运行环境**: Python 3.14.2，虚拟环境在 `./venv`
- **技术栈**: Flask + SQLite + Paramiko
- **主要功能**: 通过 SSH 连接路由器，远程查看和编辑 /etc/hosts 文件

### 今天的改动

#### 1. 清理冗余文件
- ✅ 删除了 `templates/venv` 目录（177MB）
- **原因**: templates 目录应该只存放 HTML 模板，不应包含虚拟环境
- **验证**: 本地运行测试通过，所有功能正常

#### 2. 创建全局配置
- ✅ 在 `/Users/liubin/Documents/Claude-Code/` 创建了 `CLAUDE.md`
- **用途**: 通用配置文件，适用于所有项目
- **内容**: 用户介绍、记忆系统规范、产品方法论（简洁原则）、项目管理规范

#### 3. 本地测试验证
- ✅ 安装所有依赖成功
- ✅ Flask 应用启动正常（http://localhost:5000）
- ✅ 模板文件加载正常
- ✅ 数据库文件已创建（instance/connections.db）

### 项目结构
```
edit-hosts/
├── app.py                 # Flask 主应用（路由、SSH 连接、hosts 管理）
├── requirements.txt       # Python 依赖
├── Dockerfile            # Docker 镜像构建
├── docker-compose.yml    # Docker Compose 配置
├── deploy.sh             # 一键部署脚本
├── update.sh             # 更新部署脚本
├── instance/
│   └── connections.db    # SQLite 数据库（存储 SSH 连接信息）
├── templates/
│   ├── index.html        # Dashboard 主页
│   └── hosts_view.html   # Hosts 文件查看/编辑页
└── venv/                 # Python 虚拟环境（运行环境）
```

### 运行命令
```bash
# 本地开发
cd /Users/liubin/Documents/Claude-Code/edit-hosts
source venv/bin/activate
python app.py

# Docker 部署
./deploy.sh
```

### 已知特点
- 支持华硕路由器（修改 hosts 后自动重启 dnsmasq）
- 密码以明文存储在数据库中（安全性较低，但适合个人使用）
- Debug 模式开启，开发服务器运行在 5000 端口

### 备注
- 项目可以正常运行
- 数据库已存在，无需重新初始化
- 删除 templates/venv 后无任何影响

---

## 下一步计划
（留空，待补充）
