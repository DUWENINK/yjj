# Nginx API Gateway

基于 Docker + Nginx 的统一 API 网关，监听本地 7000 端口。

## 快速开始

### 1. 启动网关

```bash
# 使用 docker-compose 启动
docker-compose up -d

# 或者使用 docker 直接启动（Windows PowerShell）
docker run -d `
  --name api-gateway `
  --network host `
  -v "${PWD}/nginx.conf:/etc/nginx/nginx.conf:ro" `
  nginx:alpine

# Linux/Mac
docker run -d \
  --name api-gateway \
  --network host \
  -v "$(pwd)/nginx.conf:/etc/nginx/nginx.conf:ro" \
  nginx:alpine
```

### 2. 查看日志

```bash
# 查看实时日志
docker-compose logs -f

# 查看 nginx 访问日志
docker exec api-gateway tail -f /var/log/nginx/access.log

# 查看 nginx 错误日志
docker exec api-gateway tail -f /var/log/nginx/error.log
```

### 3. 停止网关

```bash
docker-compose down
```

### 4. 重启网关

```bash
docker-compose restart
```

## API 端点

所有接口通过 `http://localhost:7000` 访问：

- `GET/POST /token` → 转发到 `http://127.0.0.1:8001/generate_token`
- `POST /predict` → 转发到 `http://127.0.0.1:8001/predict`
- `GET/POST /appdoc` → 转发到 `http://127.0.0.1:8001/docs`
- `POST /plant_predict` → 转发到 `http://127.0.0.1:8080/PlantOrganDetectionAPI/predict`
- `GET /health` → 健康检查端点
- `GET /` → 网关信息

## 配置说明

### nginx.conf 主要配置项

- **监听端口**: 7000
- **请求体大小限制**: 100MB（可调整）
- **超时设置**: 60 秒（可调整）
- **日志**: 访问日志和错误日志

### 修改配置

1. 编辑 `nginx.conf` 文件
2. 重新加载配置：
   ```bash
   docker-compose restart
   # 或者不重启，重新加载配置
   docker exec api-gateway nginx -s reload
   ```

## 测试

```bash
# 测试健康检查
curl http://localhost:7000/health

# 测试网关信息
curl http://localhost:7000/

# 测试 token 接口
curl http://localhost:7000/token

# 测试 predict 接口
curl -X POST http://localhost:7000/predict \
  -H "Content-Type: application/json" \
  -d '{"data": "test"}'
```

## 优势对比

与 Python FastAPI 网关相比：

✅ **性能更好**: Nginx 是高性能的反向代理服务器
✅ **资源占用少**: 内存占用远低于 Python 应用
✅ **配置简单**: 纯配置文件，无需编写代码
✅ **稳定性高**: Nginx 久经考验，生产环境首选
✅ **易于维护**: 修改配置即时生效，无需重新部署代码
✅ **扩展性强**: 轻松添加负载均衡、限流、缓存等功能

## 故障排查

### 检查容器状态
```bash
docker ps -a | grep api-gateway
```

### 检查 Nginx 配置语法
```bash
docker exec api-gateway nginx -t
```

### 查看详细错误信息
```bash
docker-compose logs nginx-gateway
```

### 无法访问后端服务
确保后端服务（8001 和 8080 端口）已启动，可以通过以下命令测试：
```bash
curl http://localhost:8001/generate_token
curl http://localhost:8080/PlantOrganDetectionAPI/predict
```

## 高级配置

### 添加 HTTPS

编辑 `nginx.conf`，添加 SSL 配置：

```nginx
server {
    listen 7443 ssl;
    ssl_certificate /etc/nginx/certs/cert.pem;
    ssl_certificate_key /etc/nginx/certs/key.pem;
    # ... 其他配置
}
```

### 添加负载均衡

```nginx
upstream token_service {
    server host.docker.internal:8001;
    server host.docker.internal:8002;
    server host.docker.internal:8003;
}
```

### 添加限流

```nginx
http {
    limit_req_zone $binary_remote_addr zone=mylimit:10m rate=10r/s;

    server {
        location /predict {
            limit_req zone=mylimit burst=20;
            # ... 其他配置
        }
    }
}
```
