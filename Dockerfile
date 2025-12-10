# 如果需要自定义镜像，可以使用这个 Dockerfile
FROM nginx:alpine

# 复制配置文件
COPY nginx.conf /etc/nginx/nginx.conf

# 暴露端口
EXPOSE 7000

# 健康检查
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget --quiet --tries=1 --spider http://localhost:7000/health || exit 1

# 启动 Nginx
CMD ["nginx", "-g", "daemon off;"]
