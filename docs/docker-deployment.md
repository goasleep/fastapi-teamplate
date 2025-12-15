# Docker 部署指南

## 快速开始

### 前置要求
- Docker 20.10+
- Docker Compose 2.0+

### 基础部署

```bash
# 启动服务
docker-compose up -d

# 验证服务
curl http://localhost:8000/heartbeat
```

服务地址：
- API：http://localhost:8000
- 文档：http://localhost:8000/docs

## 配置说明

### 环境变量配置

#### 方式 1：修改 docker-compose.yml
```yaml
environment:
  - ENVIRONMENT=production
  - LOG__LEVEL=INFO
  - SERVER__HOST=0.0.0.0
```

#### 方式 2：使用 .env 文件
```bash
# .env
ENVIRONMENT=production
LOG__LEVEL=INFO
SERVER__PORT=8000
CORS__ORIGINS=https://yourdomain.com
```

### 生产环境推荐配置

```yaml
environment:
  - ENVIRONMENT=production
  - LOG__LEVEL=INFO
  - LOG__FORMAT=json
  - LOG__FILE_PATH=/var/log/micro-backend/app.log
  - SERVER__HOST=0.0.0.0
  - SERVER__PORT=8000
  - CORS__ORIGINS=https://yourdomain.com
  - API__DOCS_URL=/internal/docs
```

## 日志管理

### 查看日志
```bash
# 容器日志
docker-compose logs -f micro-backend

# 文件日志（挂载到 ./logs/）
tail -f logs/app.log
```

### 日志轮转配置
```bash
LOG__FILE_MAX_SIZE=52428800    # 50MB
LOG__FILE_BACKUP_COUNT=10      # 保留10个备份
```

## 常用命令

### 服务管理
```bash
# 启动服务
docker-compose up -d

# 停止服务
docker-compose down

# 重新构建并启动
docker-compose up -d --build

# 查看服务状态
docker-compose ps
```

### 多实例部署
```bash
# 启动 3 个实例
docker-compose up -d --scale micro-backend=3
```

### 进入容器调试
```bash
docker-compose exec micro-backend bash
```

## 故障排除

### 常见问题

#### 容器启动失败
```bash
# 查看错误日志
docker-compose logs micro-backend
```

#### 端口冲突
```bash
# 修改 docker-compose.yml 中的端口映射
ports:
  - "8080:8000"  # 改为其他端口
```

#### 健康检查失败
```bash
# 手动检查健康状态
docker-compose exec micro-backend curl -f http://127.0.0.1:8000/heartbeat
```

### 性能监控
```bash
# 查看资源使用
docker stats micro-backend

# 查看容器详情
docker inspect micro-backend
```

## 升级维护

### 应用升级
```bash
# 拉取最新代码
git pull

# 重新构建并启动
docker-compose up -d --build
```

### 清理资源
```bash
# 清理未使用的镜像
docker image prune -f

# 清理系统资源
docker system prune -f