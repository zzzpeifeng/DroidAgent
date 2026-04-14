# DroidAgent - Android UI 自动化智能助手

DroidAgent 是一个基于大语言模型（LLM）的 Android UI 自动化工具。它通过理解用户的自然语言指令，自动分析当前屏幕状态并执行相应的操作，实现智能化的 Android 设备控制。

## ✨ 核心特性

- 🤖 **智能规划**：基于 LLM 理解用户意图，自动生成操作计划
- 📱 **UI 感知**：实时分析 Android UI 层级结构，精准定位元素
- 🔄 **自愈机制**：内置环路检测和恢复机制，避免无限循环
- 📝 **结构化输出**：严格的 JSON 格式输出，确保操作可靠性
- 🔍 **多策略点击**：支持文本、资源 ID、坐标等多种元素定位方式
- 📊 **完整日志**：详细的步骤记录和问题追踪

## 🏗️ 项目结构

```
DroidAgent/
├── core/                      # 核心模块
│   ├── agent.py              # AI Agent 核心逻辑，负责调用 LLM 进行决策
│   ├── device.py             # Android 设备封装，提供安全的点击和输入操作
│   ├── parser.py             # UI 树解析器，简化 XML 层级结构
│   ├── action_executor.py    # 动作执行器，将计划转换为实际操作
│   ├── recovery.py           # 恢复机制，检测并处理环路问题
│   └── runner.py             # 任务运行器，协调整个自动化流程
├── prompts/                   # 系统提示词
│   ├── system_prompt_cn.md   # 中文系统提示词
│   └── system_prompt.md      # 英文系统提示词
├── utils/                     # 工具模块
│   └── logger.py             # 日志工具
├── logs/                      # 运行日志目录
├── main.py                    # 主入口程序
├── requirements.txt           # Python 依赖包
├── .env.example              # 环境变量示例
└── .env                      # 环境变量配置（需自行创建）
```

## 🚀 快速开始

### 前置要求

1. **Python 环境**：Python 3.8+
2. **Android 设备**：物理设备或模拟器
3. **ADB 调试**：启用 USB 调试并正确连接设备

### 安装步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd DroidAgent
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **配置环境变量**
```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 API 密钥：
```env
Z_API_KEY=your_api_key_here
Z_BASE_URL=https://api.deepseek.com
Z_MODEL=deepseek-chat
```

支持的配置项：
- `Z_API_KEY` 或 `OPENAI_API_KEY`：API 密钥（必需）
- `Z_BASE_URL` 或 `OPENAI_BASE_URL`：API 基础 URL（可选）
- `Z_MODEL` 或 `OPENAI_MODEL`：模型名称（可选，默认 gpt-4o-mini）

4. **连接 Android 设备**
```bash
adb devices  # 确认设备已连接
```

5. **运行程序**
```bash
python main.py
```

### 使用方式

程序启动后进入交互模式，输入你的任务指令：

```
Enter your Android task instruction: 打开设置应用
```

支持的指令示例：
- "打开微信"
- "在搜索框中输入 'Hello World'"
- "点击登录按钮"
- "返回上一页"

输入 `exit`、`quit` 或 `q` 退出程序。

## 🔧 技术架构

### 工作流程

```
用户指令 → 收集设备状态 → LLM 规划 → 执行操作 → 记录历史
                ↑                                    |
                └──────────── 循环直到完成 ──────────┘
```

1. **状态收集**：获取当前 Activity 和简化的 UI 树
2. **智能规划**：LLM 分析当前状态，生成下一步操作
3. **环路检测**：检查是否出现重复状态，必要时触发恢复
4. **动作执行**：将计划转换为实际的设备操作
5. **日志记录**：记录每一步的执行情况

### 支持的操作类型

- `CLICK_TEXT`：按文本内容点击
- `CLICK_ID`：按资源 ID 点击
- `CLICK_BOUNDS`：按坐标点击
- `INPUT_TEXT`：输入文本
- `SWIPE`：滑动屏幕
- `BACK`：返回上一页
- `WAIT`：等待
- `FINISH`：任务完成

### 核心技术栈

- **uiautomator2**：Android UI 自动化框架
- **OpenAI SDK**：与大语言模型交互
- **Pillow**：图像处理支持
- **python-dotenv**：环境变量管理

## 📋 开发指南

### 添加新的操作类型

1. 在 `prompts/system_prompt_cn.md` 中添加新操作类型的说明
2. 在 `core/action_executor.py` 中实现执行逻辑
3. 更新 `core/agent.py` 中的参数验证

### 自定义系统提示词

可以修改 `prompts/system_prompt_cn.md` 来调整 AI 的行为策略，或者在初始化 `DroidAgent` 时指定自定义提示词路径：

```python
agent = DroidAgent(
    api_key="your_key",
    system_prompt_path="path/to/custom_prompt.md"
)
```

### 日志查看

所有运行日志保存在 `logs/` 目录下，文件名格式为 `droid_agent_YYYYMMDD_HHMMSS.log`。

## ⚠️ 注意事项

1. **安全第一**：确保 ADB 调试已启用，并在受控环境中使用
2. **权限要求**：某些操作可能需要额外的 Android 权限
3. **网络依赖**：需要稳定的网络连接以调用 LLM API
4. **设备兼容性**：不同 Android 版本的 UI 结构可能有所差异
5. **成本控制**：LLM 调用会产生费用，注意监控使用量

## 🐛 常见问题

**Q: 设备连接失败？**
- 检查 USB 调试是否启用
- 运行 `adb devices` 确认设备已识别
- 尝试重新插拔 USB 线或重启 ADB 服务

**Q: LLM 返回无效 JSON？**
- 检查 API 密钥是否正确
- 确认网络连接正常
- 查看日志文件获取详细错误信息

**Q: 操作执行不准确？**
- 尝试提供更具体的指令
- 检查 UI 元素是否有唯一标识
- 查看日志了解 AI 的决策过程

## 📄 许可证

本项目仅供学习和研究使用。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**提示**：首次使用时建议从简单的任务开始，逐步熟悉系统的工作方式。
