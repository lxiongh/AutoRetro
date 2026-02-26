"""屏幕捕获服务"""
import io
import base64
from typing import Tuple
import mss
import mss.tools
import numpy as np
from PIL import Image


class ScreenCapture:
    """屏幕捕获器"""
    
    def __init__(self, scale: float = 0.5):
        self.scale = scale
        self._sct = mss.mss()
    
    def capture_region(self, region: dict | None = None) -> Tuple[np.ndarray, bytes]:
        """
        捕获屏幕区域
        region: {"top": y, "left": x, "width": w, "height": h} 或 None 表示全屏
        返回: (numpy数组, base64编码的JPEG字节)
        """
        monitor = region if region else self._sct.monitors[0]
        screenshot = self._sct.grab(monitor)
        
        # 转换为numpy数组 (BGRA -> BGR)
        img = np.array(screenshot)
        img = img[:, :, :3]  # 去掉alpha通道
        
        # 缩放
        if self.scale != 1.0:
            from PIL import Image
            pil_img = Image.fromarray(img)
            new_size = (int(pil_img.width * self.scale), int(pil_img.height * self.scale))
            pil_img = pil_img.resize(new_size, Image.Resampling.LANCZOS)
            img = np.array(pil_img)
        
        # 编码为JPEG
        pil_img = Image.fromarray(img)
        buffer = io.BytesIO()
        pil_img.save(buffer, format="JPEG", quality=85)
        jpeg_bytes = buffer.getvalue()
        b64_bytes = base64.b64encode(jpeg_bytes).decode("utf-8")
        
        return img, b64_bytes
    
    def capture_full_screen(self) -> Tuple[np.ndarray, str]:
        """捕获全屏，返回numpy数组和base64字符串"""
        img, b64 = self.capture_region(None)
        return img, b64
    
    def get_monitors(self) -> list:
        """获取所有显示器信息"""
        return self._sct.monitors
    
    def close(self):
        """关闭资源"""
        self._sct.close()
