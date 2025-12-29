# 🚀 Release Master Agent (CICD-Agent)

> 一个基于 ReAct 架构的 AI 驱动 DevOps Agent，用于自动化移动端发布流程。
>
> **状态**: 🚧 开发中

[English](README.md) | [中文文档](README_CN.md)

## 📖 简介

**CICD-Agent** 是一个基于 **LangGraph** 和 **Python** 构建的智能发布自动化工具。它模仿高级发布经理的认知工作流，编排真实的 DevOps 工具以确保高质量的移动应用发布。

Agent 处理端到端的决策过程：

* **真实构建执行 (Real Build Execution)**: **(已升级!)** 触发真实的 Gradle 任务 (`assembleDebug/Release`)。支持 **标准 Android** 和 **Kotlin Multiplatform (KMP)** 项目结构。根据分支自动定位并重命名 APK 制品。
* **发布前检查 (Pre-flight Checks)**: (Mock) 验证是否通过 Bugly/Sentry 模拟解决了致命崩溃。
* **静态安全分析 (Static Security Analysis)**: 使用 **Androguard** 解析二进制 APK，验证包完整性、SDK 版本、**Debug 签名**，并检测高风险权限。
* **真机性能测试 (Real Device Performance)**: 使用 **ADB** 安装 APK（自动授予权限），执行 **冷启动** (强制停止 -> 启动)，并实时分析内存使用情况 (PSS)。

## 🏗️ 架构

本项目实现了 **ReAct (推理 + 行动)** 模式。Agent 作为一个中央“大脑”，根据当前状态和观察结果从工具箱中动态选择工具。

```mermaid
graph LR
    subgraph AgentSystem ["🤖 Agent 系统"]
        direction TB
        Memory[("🧠 记忆/上下文")]
        Reasoning["⚡ 推理引擎 (大脑)"]
        Memory <--> Reasoning
    end

    subgraph ToolKit ["🛠️ 工具箱"]
        direction TB
        T_Build["1. 🔨 真实 Gradle 构建器"]
        T_Crash["2. 🔎 Crashlytics (模拟)"]
        T_Audit["3. 🛡️ 静态分析 (Androguard)"]
        T_Perf["4. 📱 真机测试 (ADB)"]
    end

    User("👤 用户输入") ==> Reasoning
    Reasoning -- "行动" --> ToolKit
    ToolKit -- "观察" --> Reasoning
    Reasoning ==> FinalResult["📝 最终报告"]
```

## 🛠️ 技术栈

* **核心**: Python 3.10+
* **包管理器**: `uv` (超快 Python 包安装器)
* **编排**: LangGraph (有状态的多角色应用)
* **LLM 集成**: LangChain + Ollama (Llama3 / Qwen)
* **构建系统**: Gradle (Android / KMP)
* **静态分析**: Androguard (APK 逆向工程)
* **移动端桥接**: Android Debug Bridge (ADB)

## ⚡ 快速开始

本项目使用 **Ollama** 进行本地推理，使用 **uv** 进行依赖管理。

### 🛠️ 前置条件

1.  **安装 uv** (包管理器):
    ```bash
    # macOS / Linux (通过 Homebrew)
    brew install uv
    
    # 或通过 Curl (通用)
    # curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

2.  **环境设置 (真实构建的关键)**:
    * **Java JDK**: 安装版本 11 或 17 (需设置 `JAVA_HOME`)。
    * **Android SDK**: 已安装 (需设置 `ANDROID_HOME`)。
    * **ADB Tools**: 确保 `adb` 在系统 PATH 中，并且 Android 设备/模拟器已连接。

3.  **LLM 设置**:
    * 下载 [Ollama](https://ollama.com/)。
    * 启动服务: `ollama serve`
    * 拉取模型: `ollama pull qwen3:8b` (需匹配 `llm_configs.py`)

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

3.  **配置目标项目 ⚙️**:
    你 **无需** 再手动提供 APK 文件。直接让 Agent 指向你的 Android 源码即可。

    编辑 `src/cicd_assistant/main.py`:

    ```python
    # 1. Android/KMP 项目根目录路径 (包含 gradlew 的文件夹)
    android_project_root = "/path/to/your/project"

    # 2. App 详情 (必须匹配 AndroidManifest.xml 和 ADB 输出)
    # 提示: 运行 `adb shell dumpsys window | grep mCurrentFocus` 来查找这些信息。
    target_package = "com.example.app"
    target_activity = ".MainActivity"

    # 3. 构建变体 (对于未签名的 CI 测试，推荐使用 "debug")
    target_variant = "debug"
    ```

4.  **连接设备**:
    确保设备/模拟器已连接并授权:
    ```bash
    adb devices
    ```

5.  **运行 Agent**:
    ```bash
    uv run src/cicd_assistant/main.py
    ```

## 📝 输出

Agent 将自动执行以下步骤：
1.  从源码 **构建** 项目并将 APK 保存到 `src/fixtures/`。
2.  **审计** 生成的 APK。
3.  在真机上 **安装并启动** APK (冷启动)。
4.  在 `outputs/release_report.md` 生成 **最终报告**。

## ❓ 常见问题 (Troubleshooting)

* **ADB Error: Device not found**: 确保设备在 `adb devices` 中可见。
* **Error type 3: Activity class does not exist**: 仔细检查 `main.py` 中的 `target_package` 和 `target_activity`。包名必须与手机上安装的完全一致。
* **Install Failed (No Certificates)**: 确保 `target_variant` 设置为 `"debug"`。Release 构建需要在 `build.gradle` 中配置签名信息。

## 📄 许可证

MIT