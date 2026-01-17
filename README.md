# 🖥️ 服务器监控面板

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.3+-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

一个美观、实时的服务器监控Web面板，支持Windows和Linux系统，提供全面的系统资源监控功能。

![Dashboard Preview](static/page.png)

## ✨ 功能特性

### 🔍 系统监控
- **CPU监控**: 实时使用率、主频、温度（如果可用）
- **内存监控**: 使用率、已用/总计内存、交换分区状态
- **硬盘监控**: 实时读写速率、I/O统计
- **网络监控**: 实时上传/下载速率、数据包统计

### 🎮 GPU监控
- **Nvidia GPU支持**: 功率、显存使用率、温度
- **多GPU支持**: 同时监控多个GPU设备
- **智能检测**: 自动检测GPU可用性

### 📊 进程监控
- **Top进程**: CPU和内存占用最高的Top 8进程
- **实时更新**: 每2秒刷新进程列表
- **详细信息**: PID、进程名、资源占用率

### 🎨 界面特色
- **现代化设计**: 使用Tailwind CSS构建响应式界面
- **实时更新**: 自动刷新监控数据
- **深色友好**: 优雅的配色方案
- **移动适配**: 完美支持移动设备

## 🚀 快速开始

### 环境要求
- Python 3.7+
- pip包管理器

### 安装步骤

1. **克隆仓库**
```bash
git clone https://github.com/xjackzenvey/server-monitor-panel.git
cd server-monitor-panel
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **启动服务**
```bash
python app.py
```

4. **访问面板**
打开浏览器访问: `http://localhost:60000`

服务绑定在 `0.0.0.0:60000`，支持从网络中的其他设备访问。

## 📋 API文档

### 基础端点
- `GET /` - 主页面
- `GET /api/all` - 获取所有监控数据

### 专项监控端点
- `GET /api/system` - 系统信息
- `GET /api/cpu` - CPU详细信息
- `GET /api/memory` - 内存使用情况
- `GET /api/disk` - 硬盘I/O统计
- `GET /api/network` - 网络I/O统计
- `GET /api/gpu` - GPU信息（如果可用）
- `GET /api/processes` - Top进程列表

### 响应格式示例
```json
{
  "cpu": {
    "usage": 45.2,
    "frequency": 2400.0,
    "temperature": 65.5,
    "count": 8
  },
  "memory": {
    "percentage": 62.3,
    "used": 8589934592,
    "total": 13743895347,
    "available": 5153960755
  }
}
```

## 🖥️ 跨平台支持

| 操作系统 | CPU | 内存 | 硬盘 | 网络 | GPU | 进程 |
|---------|-----|------|------|------|-----|------|
| Windows | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Linux   | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| macOS   | ✅ | ✅ | ✅ | ✅ | ⚠️ | ✅ |

✅ 完全支持 | ⚠️ 部分支持 | ❌ 不支持

## 🔧 配置选项

### 基本配置
在 [`app.py`](app.py) 中可以修改以下配置：

```python
# 更新间隔（秒）
UPDATE_INTERVAL = 2

# 绑定地址和端口
HOST = '0.0.0.0'
PORT = 60000
```

### GPU监控配置
GPU监控功能会自动检测系统是否支持：
- 需要安装Nvidia驱动
- 需要安装nvidia-smi工具（通常随Nvidia驱动一起安装）
- 不再依赖GPUtil库，使用系统自带的nvidia-smi命令

## 🛡️ 安全建议

1. **生产环境部署**
   - 使用反向代理（如Nginx）
   - 配置HTTPS证书
   - 设置访问控制

2. **网络访问**
   - 默认绑定 `0.0.0.0`，允许所有网络访问
   - 如需限制访问，可修改为 `127.0.0.1`

3. **权限管理**
   - 某些系统信息可能需要管理员权限
   - 建议以普通用户身份运行，提高安全性

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

### 开发环境设置
```bash
# 克隆项目
git clone https://github.com/your-username/server-monitoring-panel.git

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 启动开发服务器
python app.py
```

### 提交规范
- 使用清晰的提交信息
- 添加适当的测试
- 更新相关文档


## 🙏 致谢

- [Flask](https://flask.palletsprojects.com/) - 优秀的Python Web框架
- [psutil](https://github.com/giampaolo/psutil) - 系统监控库
- [Tailwind CSS](https://tailwindcss.com/) - 现代化CSS框架
- [Chart.js](https://www.chartjs.org/) - 图表库


---

⭐ 如果这个项目对你有帮助，请给个Star支持一下！