"""应用配置"""
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """应用设置"""
    # 服务器配置
    host: str = Field(default="0.0.0.0", description="服务监听地址")
    port: int = Field(default=8000, description="服务端口")
    
    # 屏幕捕获配置
    capture_fps: int = Field(default=10, description="屏幕捕获帧率")
    capture_scale: float = Field(default=0.5, description="捕获图像缩放比例(0-1)")
    
    # 游戏窗口配置
    game_region: str | None = Field(default=None, description="游戏区域 x,y,w,h")
    
    class Config:
        env_prefix = "AI_GAME_"


settings = Settings()
