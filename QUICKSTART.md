# 🚀 快速部署指南

5 分钟内将 Edit Hosts 应用部署到服务器！

## 前提条件

- 已安装 Docker 和 Docker Compose 的服务器
- 服务器的 SSH 访问权限

---

## 📦 第一步：准备文件

### 选项 A：使用 SCP（适合小项目）

```bash
# 在本地机器上，进入项目目录
cd edit-hosts

# 打包项目文件
tar -czf edit-hosts.tar.gz \
  app.py \
  Dockerfile \
  docker-compose.yml \
  requirements.txt \
  .dockerignore \
  templates/ \
  .env.example

# 传输到服务器（替换用户名和 IP）
scp edit-hosts.tar.gz user@192.168.1.100:/home/user/
```

### 选项 B：使用 Git（推荐）

```bash
# 在服务器上执行
git clone https://your-repo-url.git edit-hosts
cd edit-hosts
```

---

## ⚙️ 第二步：配置环境

```bash
# SSH 登录到服务器
ssh user@192.168.1.100

# 进入项目目录
cd edit-hosts  # 或 cd /home/user/edit-hosts

# 创建并编辑环境变量文件
cp .env.example .env
nano .env
```

**修改 `.env` 文件中的 SECRET_KEY**（生成随机密钥）：

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

将生成的密钥复制到 `.env` 文件中。

---

## 🏗️ 第三步：构建和启动

```bash
# 构建镜像
docker-compose build

# 启动服务（后台运行）
docker-compose up -d

# 查看运行状态
docker-compose ps
```

---

## ✅ 第四步：验证部署

```bash
# 查看日志（应该看到 "Running on http://0.0.0.0:5000"）
docker-compose logs -f web

# 按 Ctrl+C 退出日志查看
```

在浏览器中访问: **http://your-server-ip:5000**

---

## 🔄 常用命令

```bash
# 停止服务
docker-compose down

# 重启服务
docker-compose restart

# 查看日志
docker-compose logs -f

# 更新应用
git pull                    # 或重新上传文件
docker-compose down
docker-compose build
docker-compose up -d
```

---

## 🔐 安全提示

1. **修改 SECRET_KEY**: 必须修改 `.env` 中的密钥
2. **配置防火墙**: 只开放必要的端口
   ```bash
   sudo ufw allow 5000
   sudo ufw enable
   ```
3. **使用 HTTPS**: 生产环境建议配置 Nginx + SSL

---

## ❓ 遇到问题？

```bash
# 查看详细错误
docker-compose logs web

# 检查端口占用
sudo netstat -tlnp | grep 5000

# 检查磁盘空间
df -h

# 重新构建（清除缓存）
docker-compose build --no-cache
```

详细文档请查看 [DEPLOYMENT.md](./DEPLOYMENT.md)

---

## 🎉 完成！

应用已成功部署！开始使用吧！

**访问地址**: http://your-server-ip:5000
