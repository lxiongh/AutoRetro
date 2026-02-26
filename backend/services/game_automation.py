"""游戏自动化核心逻辑 - 可扩展的游戏策略"""
import time
from typing import Any
from .screen_capture import ScreenCapture
from .game_detector import GameDetector
from .automation_controller import AutomationController


class GameAutomation:
    """游戏自动化引擎 - 整合屏幕捕获、检测、控制"""
    
    def __init__(self, config: dict[str, Any] | None = None):
        config = config or {}
        self._capture_scale = config.get("capture_scale", 0.5) or 0.5
        
        self.screen = ScreenCapture(scale=self._capture_scale)
        self.detector = GameDetector(config.get("templates_dir", "templates"))
        # scale: 图像坐标到屏幕坐标的转换，捕获缩小了 capture_scale 倍
        self.controller = AutomationController(scale=self._capture_scale)
        
        self._running = False
        self._strategy = None
        self._game_config = config.get("game", {})
    
    def set_game_region(self, x: int, y: int, width: int, height: int):
        """设置游戏窗口区域"""
        self._game_config["region"] = {"x": x, "y": y, "width": width, "height": height}
        self.controller.set_region((x, y), self._capture_scale)
    
    def capture(self) -> tuple[Any, str]:
        """捕获当前屏幕"""
        region = None
        if "region" in self._game_config:
            r = self._game_config["region"]
            region = {"top": r["y"], "left": r["x"], "width": r["width"], "height": r["height"]}
        
        return self.screen.capture_region(region)
    
    def run_simple_auto_click(self, template_name: str | None = None, 
                              interval: float = 2.0, click_offset: tuple[int, int] = (0, 0)):
        """
        简单的自动点击策略
        如果提供template_name，则点击匹配到的位置；否则点击屏幕中心
        """
        def action():
            if not self._running:
                return False
            
            img, _ = self.capture()
            
            if template_name:
                match = self.detector.find_template(img, template_name)
                if match:
                    x, y, w, h = match
                    # 点击中心
                    cx = x + w // 2 + click_offset[0]
                    cy = y + h // 2 + click_offset[1]
                    self.controller.click(cx, cy)
            else:
                # 点击屏幕中心
                h, w = img.shape[:2]
                self.controller.click(w // 2, h // 2)
            
            return True
        
        self._running = True
        self.controller.run_loop(action, interval)
    
    def run_custom_strategy(self, strategy_func, interval: float = 1.0):
        """
        运行自定义策略
        strategy_func: (automation: GameAutomation) -> bool
        """
        def action():
            if not self._running:
                return False
            return strategy_func(self)
        
        self._running = True
        self.controller.run_loop(action, interval)
    
    def stop(self):
        """停止自动化"""
        self._running = False
        self.controller.stop_loop()
