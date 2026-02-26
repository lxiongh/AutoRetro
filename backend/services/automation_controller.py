"""自动化输入控制服务 - 使用 pynput 避免 tkinter 依赖"""
import threading
from typing import Callable

# 延迟导入，避免启动时加载
_mouse = None
_keyboard = None


def _get_mouse():
    global _mouse
    if _mouse is None:
        from pynput.mouse import Button, Controller
        _mouse = Controller()
    return _mouse


def _get_keyboard():
    global _keyboard
    if _keyboard is None:
        from pynput.keyboard import Controller
        _keyboard = Controller()
    return _keyboard


class AutomationController:
    """自动化控制器 - 模拟键盘鼠标操作"""
    
    def __init__(self, scale: float = 1.0, offset: tuple[int, int] = (0, 0)):
        """
        scale: 屏幕坐标缩放比例（捕获时可能缩小了）
        offset: 游戏窗口偏移 (x, y)
        """
        self.scale = scale
        self.offset = offset
        self._running = False
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
    
    def _to_screen_coords(self, x: int, y: int) -> tuple[int, int]:
        """将图像坐标转换为屏幕坐标 (scale=捕获缩放比, 图像缩小了scale倍)"""
        screen_x = int(x / self.scale) + self.offset[0]
        screen_y = int(y / self.scale) + self.offset[1]
        return (screen_x, screen_y)
    
    def click(self, x: int, y: int, button: str = "left", clicks: int = 1):
        """点击指定坐标"""
        from pynput.mouse import Button
        screen_x, screen_y = self._to_screen_coords(x, y)
        mouse = _get_mouse()
        mouse.position = (screen_x, screen_y)
        btn = Button.right if button == "right" else Button.left
        for _ in range(clicks):
            mouse.click(btn, 1)
    
    def move(self, x: int, y: int, duration: float = 0.2):
        """移动鼠标"""
        screen_x, screen_y = self._to_screen_coords(x, y)
        _get_mouse().position = (screen_x, screen_y)
    
    def press_key(self, key: str, presses: int = 1, interval: float = 0.1):
        """按下键盘按键"""
        import time
        kb = _get_keyboard()
        from pynput.keyboard import Key
        key_obj = getattr(Key, key, None) or key
        for _ in range(presses):
            kb.press(key_obj)
            kb.release(key_obj)
            time.sleep(interval)
    
    def type_text(self, text: str, interval: float = 0.05):
        """输入文本"""
        import time
        kb = _get_keyboard()
        for char in text:
            kb.type(char)
            time.sleep(interval)
    
    def hotkey(self, *keys: str):
        """组合键"""
        from pynput.keyboard import Key
        kb = _get_keyboard()
        key_objs = []
        for k in keys:
            key_objs.append(getattr(Key, k, None) or k)
        for k in key_objs:
            kb.press(k)
        for k in reversed(key_objs):
            kb.release(k)
    
    def set_region(self, offset: tuple[int, int], scale: float = 1.0):
        """设置游戏区域"""
        self.offset = offset
        self.scale = scale
    
    def run_loop(self, action_callback: Callable[[], bool], interval: float = 1.0):
        """
        在后台线程中运行自动化循环
        action_callback: 返回False时停止
        interval: 每次动作间隔(秒)
        """
        def _loop():
            while not self._stop_event.is_set():
                try:
                    if not action_callback():
                        break
                except Exception:
                    pass
                self._stop_event.wait(interval)
        
        self._running = True
        self._stop_event.clear()
        self._thread = threading.Thread(target=_loop, daemon=True)
        self._thread.start()
    
    def stop_loop(self):
        """停止自动化循环"""
        self._running = False
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=2.0)
            self._thread = None
