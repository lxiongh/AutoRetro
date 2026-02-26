"""游戏状态检测服务 - 基于OpenCV模板匹配"""
import cv2
import numpy as np
from pathlib import Path
from typing import Optional


class GameDetector:
    """游戏状态检测器 - 使用模板匹配识别游戏元素"""
    
    def __init__(self, templates_dir: str = "templates"):
        self.templates_dir = Path(templates_dir)
        self.templates: dict[str, np.ndarray] = {}
        self._load_templates()
    
    def _load_templates(self):
        """加载模板图片"""
        if not self.templates_dir.exists():
            self.templates_dir.mkdir(parents=True, exist_ok=True)
            return
        
        for img_path in self.templates_dir.glob("*.png"):
            template = cv2.imread(str(img_path))
            if template is not None:
                self.templates[img_path.stem] = template
    
    def find_template(self, screenshot: np.ndarray, template_name: str, 
                      threshold: float = 0.8) -> Optional[tuple[int, int, int, int]]:
        """
        在截图中查找模板
        返回: (x, y, w, h) 或 None
        """
        if template_name not in self.templates:
            return None
        
        template = self.templates[template_name]
        result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        
        if max_val >= threshold:
            h, w = template.shape[:2]
            x, y = max_loc
            return (int(x), int(y), w, h)
        return None
    
    def find_all_matches(self, screenshot: np.ndarray, template_name: str,
                         threshold: float = 0.8) -> list[tuple[int, int, int, int]]:
        """查找所有匹配位置"""
        if template_name not in self.templates:
            return []
        
        template = self.templates[template_name]
        result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
        h, w = template.shape[:2]
        
        locations = np.where(result >= threshold)
        matches = []
        for pt in zip(*locations[::-1]):
            matches.append((int(pt[0]), int(pt[1]), w, h))
        
        # 去重重叠的匹配
        return self._non_max_suppression(matches)
    
    def _non_max_suppression(self, boxes: list, overlap_thresh: float = 0.5) -> list:
        """非极大值抑制，去除重叠框"""
        if len(boxes) == 0:
            return []
        
        boxes = np.array(boxes)
        x1 = boxes[:, 0]
        y1 = boxes[:, 1]
        x2 = x1 + boxes[:, 2]
        y2 = y1 + boxes[:, 3]
        
        areas = boxes[:, 2] * boxes[:, 3]
        idxs = np.argsort(areas)[::-1]
        
        keep = []
        while len(idxs) > 0:
            i = idxs[0]
            keep.append(i)
            xx1 = np.maximum(x1[i], x1[idxs[1:]])
            yy1 = np.maximum(y1[i], y1[idxs[1:]])
            xx2 = np.minimum(x2[i], x2[idxs[1:]])
            yy2 = np.minimum(y2[i], y2[idxs[1:]])
            
            w = np.maximum(0, xx2 - xx1)
            h = np.maximum(0, yy2 - yy1)
            overlap = (w * h) / areas[idxs[1:]]
            
            idxs = np.delete(idxs, np.concatenate(([0], np.where(overlap > overlap_thresh)[0] + 1)))
        
        return [tuple(boxes[i]) for i in keep]
    
    def detect_color_region(self, screenshot: np.ndarray, 
                           lower: tuple, upper: tuple) -> Optional[tuple[int, int, int, int]]:
        """
        基于颜色检测区域
        lower/upper: BGR格式的颜色范围
        """
        mask = cv2.inRange(screenshot, np.array(lower), np.array(upper))
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            largest = max(contours, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(largest)
            if w * h > 100:  # 最小面积过滤
                return (x, y, w, h)
        return None
