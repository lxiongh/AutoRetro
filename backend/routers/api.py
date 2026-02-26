"""REST API 路由"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

import state

router = APIRouter()


class CaptureResponse(BaseModel):
    """截图响应"""
    image: str  # base64
    width: int
    height: int


class RegionConfig(BaseModel):
    """区域配置"""
    x: int = 0
    y: int = 0
    width: int
    height: int


class StartAutomationRequest(BaseModel):
    """启动自动化请求"""
    template: Optional[str] = None
    interval: float = 2.0
    region: Optional[RegionConfig] = None


@router.get("/capture")
async def api_capture():
    """获取当前屏幕截图"""
    if not state.screen_capture:
        raise HTTPException(500, "屏幕捕获未初始化")
    img, b64 = state.screen_capture.capture_full_screen()
    h, w = img.shape[:2]
    return {"image": b64, "width": w, "height": h}


@router.get("/monitors")
async def api_monitors():
    """获取显示器列表"""
    if not state.screen_capture:
        raise HTTPException(500, "屏幕捕获未初始化")
    return {"monitors": state.screen_capture.get_monitors()}


@router.get("/templates")
async def api_templates():
    """获取可用的模板列表"""
    if not state.game_automation:
        raise HTTPException(500, "自动化未初始化")
    templates = list(state.game_automation.detector.templates.keys())
    return {"templates": templates}


@router.post("/automation/start")
async def api_start_automation(req: StartAutomationRequest):
    """启动自动化"""
    if not state.game_automation:
        raise HTTPException(500, "自动化未初始化")
    
    if req.region:
        state.game_automation.set_game_region(
            req.region.x, req.region.y, 
            req.region.width, req.region.height
        )
    
    state.game_automation.run_simple_auto_click(
        template_name=req.template,
        interval=req.interval
    )
    return {"status": "started"}


@router.post("/automation/stop")
async def api_stop_automation():
    """停止自动化"""
    if not state.game_automation:
        raise HTTPException(500, "自动化未初始化")
    state.game_automation.stop()
    return {"status": "stopped"}


@router.get("/automation/status")
async def api_automation_status():
    """获取自动化状态"""
    if not state.game_automation:
        return {"running": False}
    return {"running": state.game_automation._running}


@router.post("/click")
async def api_click(x: int, y: int):
    """手动点击指定坐标"""
    if not state.game_automation:
        raise HTTPException(500, "自动化未初始化")
    state.game_automation.controller.click(x, y)
    return {"ok": True}
