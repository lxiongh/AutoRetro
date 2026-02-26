"""AI 游戏自动化 - 主入口"""
import asyncio
import json
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from config import settings
from services.game_automation import GameAutomation
from services.screen_capture import ScreenCapture
from routers import api


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    import state
    state.game_automation = GameAutomation({
        "capture_scale": settings.capture_scale,
        "templates_dir": "templates"
    })
    state.screen_capture = ScreenCapture(scale=settings.capture_scale)
    yield
    if state.game_automation:
        state.game_automation.stop()
    if state.screen_capture:
        state.screen_capture.close()


app = FastAPI(
    title="AI 游戏自动化",
    description="基于屏幕识别和AI的自动玩游戏系统",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API 路由
app.include_router(api.router, prefix="/api", tags=["api"])


@app.get("/")
async def root():
    """根路径 - 返回前端页面"""
    frontend_path = Path(__file__).parent.parent / "frontend" / "dist" / "index.html"
    if frontend_path.exists():
        return FileResponse(frontend_path)
    return {"message": "AI 游戏自动化 API", "docs": "/docs"}


# 静态文件（前端构建产物）
frontend_dist = Path(__file__).parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=frontend_dist / "assets"), name="assets")


@app.websocket("/ws/screen")
async def websocket_screen_preview(websocket: WebSocket):
    """WebSocket - 实时屏幕预览流"""
    await websocket.accept()
    try:
        while True:
            cap = __import__("state").screen_capture
            if cap:
                _, b64_img = cap.capture_full_screen()
                await websocket.send_json({"type": "frame", "data": b64_img})
            await asyncio.sleep(1 / settings.capture_fps)
    except WebSocketDisconnect:
        pass
    except Exception:
        pass


@app.websocket("/ws/control")
async def websocket_control(websocket: WebSocket):
    """WebSocket - 控制通道"""
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            cmd = msg.get("command")
            
            auto = __import__("state").game_automation
            if cmd == "start" and auto:
                config = msg.get("config", {})
                template = config.get("template")
                interval = config.get("interval", 2.0)
                auto.run_simple_auto_click(template_name=template, interval=interval)
                await websocket.send_json({"type": "status", "running": True})
            
            elif cmd == "stop" and auto:
                auto.stop()
                await websocket.send_json({"type": "status", "running": False})
            
            elif cmd == "click" and auto:
                x, y = msg.get("x", 0), msg.get("y", 0)
                auto.controller.click(x, y)
                await websocket.send_json({"type": "ack", "action": "click"})
                
    except WebSocketDisconnect:
        a = __import__("state").game_automation
        if a:
            a.stop()
    except Exception as e:
        await websocket.send_json({"type": "error", "message": str(e)})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )
