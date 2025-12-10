# gateway.py
from fastapi import FastAPI, Request
import httpx
from fastapi.responses import Response

app = FastAPI(
    title="Unified API Gateway",
    description="统一网关,将多个内部服务接口对外暴露",
    version="1.0.0"
)

# 内部服务映射表
SERVICE_MAP = {
    "token": "http://127.0.0.1:8001/generate_token",
    "appdoc": "http://127.0.0.1:8001/docs",
    "predict": "http://127.0.0.1:8001/predict",
    "plant_predict": "http://127.0.0.1:8080/PlantOrganDetectionAPI/predict"
}

# 通用转发函数
async def forward_request(url: str, request: Request):
    async with httpx.AsyncClient() as client:
        method = request.method
        headers = dict(request.headers)
        # 移除可能导致问题的 headers
        headers.pop("host", None)
        headers.pop("content-length", None)
        
        body = await request.body()
        
        # 发送请求到内部服务
        resp = await client.request(
            method, 
            url, 
            headers=headers, 
            content=body, 
            timeout=60.0,
            follow_redirects=True
        )
        
        # 原封不动返回响应
        return Response(
            content=resp.content,
            status_code=resp.status_code,
            headers=dict(resp.headers),
            media_type=resp.headers.get("content-type")
        )

# 为每个内部服务创建统一外部接口
@app.api_route("/token", methods=["GET", "POST"])
async def token(request: Request):
    return await forward_request(SERVICE_MAP["token"], request)

@app.api_route("/predict", methods=["POST"])
async def predict(request: Request):
    return await forward_request(SERVICE_MAP["predict"], request)

@app.api_route("/appdoc", methods=["GET", "POST"])
async def appdoc(request: Request):
    return await forward_request(SERVICE_MAP["appdoc"], request)

@app.api_route("/plant_predict", methods=["POST"])
async def plant_predict(request: Request):
    return await forward_request(SERVICE_MAP["plant_predict"], request)