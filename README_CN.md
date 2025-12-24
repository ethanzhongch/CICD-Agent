# 🚀 发布管理智能体 (CICD-Agent)

> 基于 ReAct 架构，自动化移动端发布流程的 AI DevOps 智能体。
> 
> **状态**: 🚧 开发中

[English](README.md) | [中文文档](README_CN.md)

## 📖 简介

**CICD-Agent** 是一个基于 **LangGraph** 和 **Python** 构建的智能发布自动化工具。它模拟了高级发布经理的认知工作流，编排各种 DevOps 工具以确保移动应用的高质量发布。

该智能体负责处理端到端的决策过程：
* **构建执行 (Mock)**：触发 Gradle/Fastlane 构建逻辑并定位产物。
* **预检 (Mock)**：通过模拟 Bugly/Sentry 检查致命崩溃是否已修复。
* **静态安全分析**：**(新增!)** 使用 **Androguard** 深度解析 APK 二进制文件，验证包名完整性、SDK 版本，**检测 Debug 签名**以及高危敏感权限。
* **真机性能测试**：**(新增!)** 使用 **ADB** 在真机/模拟器上安装 APK，启动应用并实时分析内存占用 (PSS)。

## 🏗️ 架构

本项目实现了 **ReAct (Reasoning + Acting)** 模式。智能体作为一个中央“大脑”，根据当前状态和观察结果，从工具箱中动态选择工具执行任务。

```mermaid
graph LR
    subgraph AgentSystem ["🤖 智能体系统 (Agent System)"]
        direction TB
        Memory[("🧠 记忆/上下文")]
        Reasoning["⚡ 推理引擎 (大脑)"]
        Memory <--> Reasoning
    end
    
    subgraph ToolKit ["🛠️ 工具箱 (Tool Kit)"]
        direction TB
        T_Build["1. 🔨 构建器 (Mock Gradle)"]
        T_Crash["2. 🔎 崩溃检测 (Mock)"]
        T_Audit["3. 🛡️ 静态分析 (Androguard)"]
        T_Perf["4. 📱 真机测试 (ADB)"]
    end
    
    User("👤 用户输入") ==> Reasoning
    Reasoning -- "执行动作" --> ToolKit
    ToolKit -- "观察结果" --> Reasoning
    Reasoning ==> FinalResult["📝 最终报告"]
```

## 🛠️ 技术栈

  * **核心语言**: Python 3.10+
  * **包管理器**: `uv` (超快 Python 包管理器)
  * **编排框架**: LangGraph (有状态的多智能体应用)
  * **LLM 集成**: LangChain + Ollama (Llama3 / Qwen)
  * **静态分析**: Androguard (APK 逆向工程库)
  * **移动端桥接**: Android Debug Bridge (ADB)

## ⚡ 快速开始

本项目使用 **Ollama** 进行本地推理，并使用 **uv** 进行依赖管理。

### 🛠️ 前置要求

1.  **安装 uv** (包管理器):
    ```bash
    # macOS / Linux (通过 Homebrew)
    brew install uv
    
    # 或通过 Curl (通用)
    # curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

2.  **系统要求**:
    * **ADB 工具**: 确保终端可以运行 `adb` 命令，且有一台 Android 手机/模拟器已连接。
    * 下载 [Ollama](https://ollama.com/)。
    * **启动服务**: 打开 Ollama 桌面应用，或运行命令:
        ```bash
        ollama serve
        ```

3.  **拉取模型** (确保与 `llm_configs.py` 中的配置一致):
        ```bash
        ollama pull qwen3:8b
        ```

### 🚀 安装与运行

1.  **克隆仓库**:
    ```bash
    git clone https://github.com/ethanzhongch/CICD-Agent.git
    cd CICD-Agent
    ```

2.  **安装依赖**:
    ```bash
    uv sync
    ```

3.  **准备测试资源 (关键步骤) 📦**:
    为了保持仓库轻量且安全，我们**不分发** APK 文件。你必须手动提供一个测试用的 APK：
    
    1.  构建你的 Android 应用（Debug 版本）。
    2.  将 APK 重命名为：**`app-v1.0.1.apk`**
    3.  将其放置在：`src/fixtures/` 目录下。
    
    *目录结构示例:*
    ```text
    src/fixtures/app-v1.0.1.apk
    ```

4.  **配置目标应用**:
    编辑 `src/cicd_assistant/main.py` 以匹配你的 APK 信息：
    ```python
    target_package = "com.your.package.name"  # 你的包名
    target_activity = ".MainActivity"         # 你的启动 Activity
    ```

5.  **运行智能体**:
    ```bash
    # 确保 Ollama 已运行且手机已通过 USB 连接
    uv run src/cicd_assistant/main.py
    ```

## 📝 输出结果

智能体将在 `outputs/release_report.md` 生成一份报告，包含：
* 构建状态验证
* **安全审计**: 高危权限列表 & 签名证书检查
* **性能数据**: 真机实时内存占用 (PSS)
* 最终的发布决策 (Go/No-Go)

## 📄 许可证

MIT