#!/bin/bash

# Edit Hosts 应用更新脚本
# 使用方法: ./update.sh user@server-ip

set -e

SERVER=$1
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

if [ $# -eq 0 ]; then
    echo "使用方法: ./update.sh user@server-ip"
    exit 1
fi

echo -e "${YELLOW}正在更新应用...${NC}"

# 1. 打包文件
echo "打包项目文件..."
tar -czf edit-hosts-update.tar.gz \
    app.py \
    Dockerfile \
    docker-compose.yml \
    requirements.txt \
    .dockerignore \
    templates/ \
    2>/dev/null

# 2. 传输到服务器
echo "传输文件到服务器..."
scp edit-hosts-update.tar.gz $SERVER:/tmp/

# 3. 在服务器上更新
echo "在服务器上更新..."
ssh $SERVER bash << 'ENDSSH'
set -e
cd ~/edit-hosts

# 备份当前配置
if [ -f .env ]; then
    cp .env .env.backup
fi

# 解压新文件
tar -xzf /tmp/edit-hosts-update.tar.gz

# 恢复配置
if [ -f .env.backup ]; then
    cp .env.backup .env
fi

# 重新构建并启动
docker-compose down
docker-compose build
docker-compose up -d

echo "更新完成！"
ENDSSH

# 清理
rm -f edit-hosts-update.tar.gz

echo -e "${GREEN}✓ 更新完成！${NC}"
