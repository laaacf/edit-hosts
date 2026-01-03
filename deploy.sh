#!/bin/bash

# Edit Hosts 应用部署脚本
# 使用方法: ./deploy.sh user@server-ip

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查参数
if [ $# -eq 0 ]; then
    echo -e "${RED}错误: 请提供服务器地址${NC}"
    echo "使用方法: ./deploy.sh user@server-ip"
    exit 1
fi

SERVER=$1
echo -e "${GREEN}======================================${NC}"
echo -e "${GREEN}  Edit Hosts 应用部署工具${NC}"
echo -e "${GREEN}======================================${NC}"
echo ""

# 1. 检查本地文件
echo -e "${YELLOW}步骤 1/5: 检查本地文件...${NC}"
required_files=("app.py" "Dockerfile" "docker-compose.yml" "requirements.txt" ".dockerignore" ".env.example")
for file in "${required_files[@]}"; do
    if [ ! -f "$file" ]; then
        echo -e "${RED}✗ 缺少文件: $file${NC}"
        exit 1
    fi
    echo -e "${GREEN}✓ $file${NC}"
done
echo ""

# 2. 检查 templates 目录
echo -e "${YELLOW}步骤 2/5: 检查模板文件...${NC}"
if [ ! -d "templates" ]; then
    echo -e "${RED}✗ 缺少 templates 目录${NC}"
    exit 1
fi
echo -e "${GREEN}✓ templates 目录${NC}"
echo ""

# 3. 打包文件
echo -e "${YELLOW}步骤 3/5: 打包项目文件...${NC}"
tar -czf edit-hosts-deploy.tar.gz \
    app.py \
    Dockerfile \
    docker-compose.yml \
    requirements.txt \
    .dockerignore \
    .env.example \
    templates/ \
    2>/dev/null

echo -e "${GREEN}✓ 已创建 edit-hosts-deploy.tar.gz${NC}"
echo ""

# 4. 传输到服务器
echo -e "${YELLOW}步骤 4/5: 传输文件到服务器 $SERVER ...${NC}"
scp edit-hosts-deploy.tar.gz $SERVER:/tmp/
echo -e "${GREEN}✓ 文件传输完成${NC}"
echo ""

# 5. 在服务器上部署
echo -e "${YELLOW}步骤 5/5: 在服务器上部署...${NC}"
ssh $SERVER bash << 'ENDSSH'
set -e

echo "创建部署目录..."
mkdir -p ~/edit-hosts

echo "解压文件..."
tar -xzf /tmp/edit-hosts-deploy.tar.gz -C ~/edit-hosts/

echo "配置环境变量..."
cd ~/edit-hosts
if [ ! -f .env ]; then
    cp .env.example .env

    # 生成随机密钥
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))" 2>/dev/null || echo "change-this-secret-key-$(date +%s)")
    sed -i "s/your-very-secret-random-key-change-this/$SECRET_KEY/g" .env

    echo "已创建 .env 文件"
else
    echo ".env 文件已存在，跳过"
fi

echo "构建 Docker 镜像..."
docker-compose build

echo "启动服务..."
docker-compose up -d

echo ""
echo "========================================"
echo "✓ 部署完成！"
echo "========================================"
echo ""
echo "访问地址: http://$(hostname -I | awk '{print $1}'):5000"
echo ""
echo "常用命令:"
echo "  查看日志: docker-compose logs -f"
echo "  停止服务: docker-compose down"
echo "  重启服务: docker-compose restart"
echo "========================================"
ENDSSH

# 清理临时文件
echo ""
echo -e "${YELLOW}清理临时文件...${NC}"
rm -f edit-hosts-deploy.tar.gz
echo -e "${GREEN}✓ 清理完成${NC}"
echo ""

echo -e "${GREEN}======================================${NC}"
echo -e "${GREEN}  部署成功完成！${NC}"
echo -e "${GREEN}======================================${NC}"
