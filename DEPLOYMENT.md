# 🚀 Edit Hosts 应用部署指南

这是一个完整的 Docker 部署指南，帮助你将应用部署到远程服务器。

## 📋 目录

1. [准备工作](#准备工作)
2. [本地测试](#本地测试)
3. [部署到远程服务器](#部署到远程服务器)
4. [常用命令](#常用命令)
5. [故障排查](#故障排查)

---

## 准备工作

### 1️⃣ 服务器要求

- **操作系统**: Linux (推荐 Ubuntu 20.04+ / CentOS 7+)
- **内存**: 最少 512MB，推荐 1GB
- **磁盘**: 最少 1GB 可用空间
- **网络**: 开放 5000 端口

### 2️⃣ 安装 Docker 和 Docker Compose

#### Ubuntu/Debian

```bash
# 安装 Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# 启动 Docker 服务
sudo systemctl start docker
sudo systemctl enable docker

# 将当前用户添加到 docker 组（可选，避免每次 sudo）
sudo usermod -aG docker $USER

# 安装 Docker Compose
sudo apt-get update
sudo apt-get install docker-compose-plugin

# 验证安装
docker --version
docker compose version
```

#### CentOS/RHEL

```bash
# 安装 Docker
sudo yum install -y yum-utils
sudo yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
sudo yum install docker-ce docker-ce-cli containerd.io

# 启动 Docker
sudo systemctl start docker
sudo systemctl enable docker

# 安装 Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 验证安装
docker --version
docker-compose --version
```

### 3️⃣ 准备项目文件

确保你的项目目录包含以下文件：

```
edit-hosts/
├── app.py                  # Flask 应用主文件
├── Dockerfile              # Docker 镜像配置
├── docker-compose.yml      # Docker Compose 配置
├── requirements.txt        # Python 依赖
├── .dockerignore          # Docker 忽略文件
├── .env.example           # 环境变量模板
└── templates/             # HTML 模板目录
    ├── index.html
    └── hosts_view.html
```

---

## 本地测试

在部署到服务器之前，建议先在本地测试。

### 1️⃣ 构建镜像

```bash
cd edit-hosts
docker-compose build
```

### 2️⃣ 启动服务

```bash
# 创建环境变量文件
cp .env.example .env

# 编辑 .env 文件，修改 SECRET_KEY
nano .env

# 启动服务
docker-compose up -d
```

### 3️⃣ 查看日志

```bash
# 查看所有日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f web
```

### 4️⃣ 访问应用

打开浏览器访问: http://localhost:5000

### 5️⃣ 停止服务

```bash
docker-compose down
```

---

## 部署到远程服务器

### 方法一：使用 SCP 传输文件（适合小项目）

#### 1️⃣ 打包项目文件

```bash
# 在本地机器上
cd edit-hosts
tar -czf edit-hosts.tar.gz \
  app.py \
  Dockerfile \
  docker-compose.yml \
  requirements.txt \
  .dockerignore \
  templates/ \
  .env.example
```

#### 2️⃣ 传输到服务器

```bash
# 替换 user@your-server-ip 为你的服务器信息
scp edit-hosts.tar.gz user@your-server-ip:/home/user/
```

#### 3️⃣ 在服务器上解压并部署

```bash
# SSH 登录到服务器
ssh user@your-server-ip

# 解压文件
cd /home/user
mkdir -p edit-hosts
tar -xzf edit-hosts.tar.gz -C edit-hosts/
cd edit-hosts

# 配置环境变量
cp .env.example .env
nano .env  # 修改 SECRET_KEY

# 构建并启动
docker-compose build
docker-compose up -d
```

### 方法二：使用 Git（推荐）

#### 1️⃣ 在服务器上克隆项目

```bash
# SSH 登录到服务器
ssh user@your-server-ip

# 安装 Git（如果还没安装）
sudo apt-get install git  # Ubuntu/Debian
# 或
sudo yum install git      # CentOS/RHEL

# 克隆项目
git clone https://your-repo-url.git edit-hosts
cd edit-hosts
```

#### 2️⃣ 配置并启动

```bash
# 配置环境变量
cp .env.example .env
nano .env

# 构建并启动
docker-compose build
docker-compose up -d
```

### 方法三：使用 rsync 同步（适合频繁更新）

```bash
# 在本地机器上
rsync -avz --exclude 'venv' --exclude '__pycache__' \
  edit-hosts/ user@your-server-ip:/opt/edit-hosts/

# 然后 SSH 到服务器重新构建
ssh user@your-server-ip
cd /opt/edit-hosts
docker-compose build
docker-compose up -d
```

---

## 配置 Nginx 反向代理（可选但推荐）

如果需要使用 80/443 端口访问，建议配置 Nginx 反向代理。

### 1️⃣ 安装 Nginx

```bash
sudo apt-get install nginx  # Ubuntu/Debian
# 或
sudo yum install nginx      # CentOS/RHEL
```

### 2️⃣ 创建配置文件

```bash
sudo nano /etc/nginx/sites-available/edit-hosts
```

添加以下内容：

```nginx
server {
    listen 80;
    server_name your-domain.com;  # 修改为你的域名或服务器 IP

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 3️⃣ 启用配置

```bash
# 创建符号链接
sudo ln -s /etc/nginx/sites-available/edit-hosts /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 重启 Nginx
sudo systemctl restart nginx
```

### 4️⃣ 配置 SSL（使用 Let's Encrypt）

```bash
# 安装 Certbot
sudo apt-get install certbot python3-certbot-nginx

# 获取 SSL 证书
sudo certbot --nginx -d your-domain.com

# 自动续期
sudo certbot renew --dry-run
```

---

## 常用命令

### Docker Compose 命令

```bash
# 启动服务
docker-compose up -d

# 停止服务
docker-compose down

# 重启服务
docker-compose restart

# 查看日志
docker-compose logs -f

# 查看服务状态
docker-compose ps

# 进入容器
docker-compose exec web bash

# 更新并重启
docker-compose pull
docker-compose up -d --build

# 清理（删除所有容器、网络）
docker-compose down --volumes --remove-orphans
```

### Docker 命令

```bash
# 查看运行中的容器
docker ps

# 查看所有容器
docker ps -a

# 查看容器日志
docker logs -f edit-hosts

# 进入容器
docker exec -it edit-hosts bash

# 重启容器
docker restart edit-hosts

# 停止容器
docker stop edit-hosts

# 删除容器
docker rm edit-hosts

# 查看镜像
docker images

# 删除镜像
docker rmi image-name
```

---

## 故障排查

### ❌ 问题 1: 容器无法启动

**解决方案**:

```bash
# 查看详细日志
docker-compose logs web

# 检查端口占用
sudo netstat -tlnp | grep 5000

# 检查磁盘空间
df -h
```

### ❌ 问题 2: 数据库无法写入

**解决方案**:

```bash
# 检查权限
ls -la instance/

# 修复权限
sudo chown -R $USER:$USER instance/
chmod -R 755 instance/
```

### ❌ 问题 3: 无法连接到远程主机

**解决方案**:

- 检查目标主机是否可达
- 检查 SSH 端口是否正确
- 检查防火墙设置
- 查看应用日志: `docker-compose logs -f web`

### ❌ 问题 4: 内存不足

**解决方案**:

```bash
# 增加 swap 空间
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# 或者调整 docker-compose.yml 中的资源限制
```

### ❌ 问题 5: 镜像构建失败

**解决方案**:

```bash
# 清理 Docker 缓存
docker system prune -a

# 重新构建
docker-compose build --no-cache
```

---

## 安全建议

1. **修改 SECRET_KEY**: 务必修改 `.env` 文件中的密钥
   ```bash
   # 生成随机密钥
   python3 -c "import secrets; print(secrets.token_hex(32))"
   ```

2. **配置防火墙**: 只开放必要的端口
   ```bash
   sudo ufw allow 80
   sudo ufw allow 443
   sudo ufw enable
   ```

3. **定期更新**: 定期更新 Docker 镜像和系统包
   ```bash
   docker-compose pull
   docker-compose up -d --build
   ```

4. **备份数据**: 定期备份数据库
   ```bash
   # 备份 instance 目录
   tar -czf backup-$(date +%Y%m%d).tar.gz instance/
   ```

5. **使用 HTTPS**: 配置 SSL 证书加密传输

---

## 性能优化

### 1️⃣ 调整 Gunicorn Workers

编辑 `docker-compose.yml`:

```yaml
services:
  web:
    # ...
    command: gunicorn --bind 0.0.0.0:5000 --workers 4 --threads 2 --timeout 120 app:app
```

### 2️⃣ 启用 Docker BuildKit

```bash
export DOCKER_BUILDKIT=1
docker-compose build
```

### 3️⃣ 使用多阶段构建（适用于大型应用）

可以优化 Dockerfile 以减小镜像大小。

---

## 监控和日志

### 查看实时日志

```bash
docker-compose logs -f web
```

### 日志轮转

创建 `/etc/logrotate.d/docker-compose`:

```
/opt/edit-hosts/logs/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
}
```

---

## 更新应用

当需要更新应用时：

```bash
# 拉取最新代码
git pull  # 或重新上传文件

# 重新构建并启动
docker-compose down
docker-compose build
docker-compose up -d

# 查看状态
docker-compose ps
docker-compose logs -f
```

---

## 完成！

🎉 恭喜！你已经成功部署了 Edit Hosts 应用。

如有问题，请查看日志文件或联系技术支持。

**应用访问地址**: http://your-server-ip:5000
