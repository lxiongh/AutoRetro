# AI 游戏自动化

基于屏幕识别和自动化控制的 AI 自动玩游戏前后端工程。支持实时屏幕预览、模板匹配点击、自定义策略扩展。

## 功能特性

- **实时屏幕预览**：WebSocket 流式传输当前屏幕画面
- **模板匹配**：基于 OpenCV 识别游戏内元素并自动点击
- **灵活配置**：支持全屏/区域捕获、点击间隔、目标模板选择
- **手动点击**：在预览画面上点击可触发对应坐标的鼠标点击
- **前后端分离**：React 前端 + FastAPI 后端，REST API + WebSocket

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3.10+, FastAPI, OpenCV, mss, pynput |
| 前端 | React 18, Vite |
| 通信 | REST API, WebSocket |

## 项目结构

```
.
├── backend/                 # 后端
│   ├── main.py             # 入口
│   ├── config.py           # 配置
│   ├── state.py            # 全局状态
│   ├── requirements.txt
│   ├── routers/            # API 路由
│   ├── services/           # 核心服务
│   │   ├── screen_capture.py   # 屏幕捕获
│   │   ├── game_detector.py    # 模板匹配
│   │   ├── automation_controller.py  # 输入控制
│   │   └── game_automation.py  # 自动化引擎
│   └── templates/          # 模板图片 (PNG)
└── frontend/               # 前端
    ├── src/
    │   ├── App.jsx
    │   └── ...
    └── package.json
```

## 快速开始

### 1. 后端

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

后端默认运行在 `http://localhost:8000`，API 文档：`http://localhost:8000/docs`

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

前端开发服务器：`http://localhost:5173`，会代理 API 和 WebSocket 到后端。

### 3. 生产部署（前后端一体）

```bash
cd frontend && npm run build
cd ../backend && python main.py
```

访问 `http://localhost:8000` 即可使用完整应用。

## 使用说明

1. **无模板模式**：不选择模板时，系统按设定间隔点击屏幕中心，适合简单重复操作。
2. **模板模式**：将需要识别的游戏元素截图保存为 PNG，放入 `backend/templates/`，文件名即模板名（如 `attack_button.png` → 模板名 `attack_button`）。选择该模板后，系统会识别并点击匹配位置。
3. **手动点击**：在实时预览画面上点击，可触发该坐标的鼠标点击，用于测试或临时操作。

## 环境变量

| 变量 | 说明 | 默认 |
|------|------|------|
| AI_GAME_HOST | 服务地址 | 0.0.0.0 |
| AI_GAME_PORT | 服务端口 | 8000 |
| AI_GAME_CAPTURE_FPS | 屏幕捕获帧率 | 10 |
| AI_GAME_CAPTURE_SCALE | 捕获缩放 (0-1) | 0.5 |

## 扩展开发

- **自定义策略**：在 `game_automation.py` 中实现 `run_custom_strategy(strategy_func)`，传入自定义逻辑函数。
- **颜色检测**：`GameDetector.detect_color_region()` 支持按 BGR 颜色范围检测区域。
- **多模板**：`find_all_matches()` 可获取所有匹配位置，用于批量操作。

## 注意事项

- 本工具仅供学习与个人娱乐，请勿用于违反游戏条款或法律法规的场景。
- 自动化操作可能被游戏反作弊系统检测，使用需自行承担风险。
- Linux 下 PyAutoGUI 可能需要 `sudo` 或 X11 权限。

## License

Apache-2.0
