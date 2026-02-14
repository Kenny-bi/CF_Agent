# CF Agent - Codeforces 算法竞赛 AI 助手

> 🤖 一款基于 AI 的算法竞赛辅助工具，帮助你更高效地刷题和提升

---

## 📖 目录

- [项目简介](#-项目简介)
- [快速开始](#-快速开始)
- [功能详解](#-功能详解)
  - [1. 启动监听器](#1-启动监听器)
  - [2. 多轮对话](#2-多轮对话)
  - [3. 分析历史](#3-分析历史)
  - [4. 错误分析](#4-错误分析)
  - [5. 赛后复盘](#5-赛后复盘)
- [配置说明](#-配置说明)
- [项目结构](#-项目结构)

---

## 📖 项目简介

CF Agent 是一个为 Codeforces 竞赛选手设计的智能助手：

| 功能 | 描述 |
|------|------|
| 🎯 自动感知 | 监听浏览器插件，一键获取题目数据 |
| 🧠 AI 分析 | 调用智谱 GLM 大模型，提供思路引导 |
| 💬 多轮对话 | 追问 AI 获取更多提示 |
| 🔍 错误分析 | AI 分析代码错误原因，指出思维误区 |
| 📝 赛后复盘 | 生成总结笔记，自动归档到 Obsidian |

> **设计理念**：授人以鱼不如授人以渔 —— 帮助你学会思考，而不是帮你做题

---

## 🚀 快速开始

### 安装

```bash
# 1. 安装依赖
pip install flask zhipuai

# 2. 配置 API Key（编辑 core/config.py）
ZHIPU_API_KEY = "你的智谱API_Key"

# 3. 安装浏览器插件 Competitive Companion
# Chrome: https://chrome.google.com/webstore/detail/competitive-companion/cjnmckjndlpiamhfimnnjmnckgghkjbl
# 配置：Port = 10042, Method = POST
```

### 启动

```bash
python main.py          # 交互式菜单（推荐新手）
python main.py listen   # 直接启动监听器
```

---

## 🎛️ 功能详解

### 1. 启动监听器

**作用**：接收浏览器插件发送的题目数据，自动创建文件夹和 AI 分析

**启动方式**：
```bash
python main.py listen
# 或
python main.py          # 选择菜单 1
```

**使用步骤**：
```
1. 运行 python main.py listen
2. 看到 "正在监听端口: 10042" 表示启动成功
3. 打开 Codeforces 题目页面（如 https://codeforces.com/problemset/problem/1920/A）
4. 点击浏览器右上角的 Competitive Companion 插件图标（绿色加号）
5. CF Agent 自动接收数据：
   ✅ 创建 problems/CF1920/A/ 文件夹
   ✅ 生成 main.cpp（包含题目信息和模板）
   ✅ 保存 tests.json（样例数据）
   ✅ 保存 problem.json（题目信息）
   ✅ AI 流式分析并输出
   ✅ 保存 analysis.md
   ✅ 归档到 Obsidian
```

**生成的文件夹结构**：
```
problems/
└── CF1920_D2/          # 比赛名
    └── A/              # 题号
        ├── main.cpp    # 你的代码
        ├── tests.json  # 样例数据
        ├── problem.json
        └── analysis.md # AI 分析
```

---

### 2. 多轮对话

**作用**：在 AI 分析后继续追问，获取更多提示

**启动方式**：
```bash
python main.py chat
# 或
python main.py          # 选择菜单 2
```

**使用步骤**：
```
1. 运行 python main.py chat
2. 选择一道之前分析过的题目
3. 进入对话模式
```

**对话指令**：
| 指令 | 作用 |
|------|------|
| `/hint` | 请求更多提示 |
| `/explain` | 让 AI 换种方式解释 |
| `/key` | 询问关键点 |
| `/save` | 保存对话历史 |
| `/quit` | 退出对话 |

**示例**：
```
🧑 你：/hint
🤖 AI：让我给你更多提示...
   你可以考虑一下：如果从小到大排序会怎样？

🧑 你：我还是不太懂
🤖 AI：好的，让我换一种方式解释...
```

---

### 3. 分析历史

**作用**：查看所有分析过的题目记录

**启动方式**：
```bash
python main.py history
# 或
python main.py          # 选择菜单 3
```

**使用步骤**：
```
1. 运行 python main.py history
2. 使用命令查看记录
```

**命令列表**：
| 命令 | 作用 |
|------|------|
| `list` | 列出所有记录 |
| `view 1` | 查看第 1 条记录 |
| `search 贪心` | 搜索包含"贪心"的记录 |
| `stats` | 查看统计信息 |
| `quit` | 退出 |

---

### 4. 错误分析

**作用**：当你遇到错误时，AI 帮你分析错误原因和思维误区

**启动方式**：
```bash
python main.py error
# 或
python main.py          # 选择菜单 4
```

**使用步骤**：
```
1. 运行 python main.py error
2. 选择一道题目
3. 输入错误信息（如：Runtime Error on test 3）
4. AI 分析并输出：
   🔍 错误类型分析
   🧠 思维误区
   💡 调试引导
   📚 知识点回顾
5. 分析结果保存到 error_analysis.md
```

**示例输入**：
```
请输入错误信息：
Runtime Error on test 3
（输入空行结束）

🤖 正在分析错误...
------------------------------------------------------------
### 🔍 错误类型分析
Runtime Error 通常是数组越界或除以零...

### 🧠 思维误区
你的循环条件 i <= n 可能导致越界...

### 💡 调试引导
1. 检查数组 arr[n] 的大小是否足够
2. 检查循环边界条件
3. 添加边界检查
```

---

### 5. 赛后复盘

**作用**：完成题目后生成总结笔记，自动归档到 Obsidian

**启动方式**：
```bash
python main.py review
# 或
python main.py          # 选择菜单 5
```

**使用步骤**：
```
1. 运行 python main.py review
2. 选择一道题目
3. 回答问题：
   - 这道题解决了吗？(y/n)
   - 花费了多少时间？
   - 有什么想记录的笔记？
4. AI 生成复盘笔记并保存到 Obsidian
```

**复盘笔记内容**：
```markdown
# 题目名 - 赛后复盘

## 📝 复盘总结
### 📊 题目回顾
### ✅ 做对的地方
### ❌ 出错的地方
### 💡 核心知识点
### 📈 提升建议

## 💻 最终代码
```

---

## ⚙️ 配置说明

编辑 `core/config.py`：

```python
# 必填：智谱 API Key（从 https://open.bigmodel.cn/ 获取）
ZHIPU_API_KEY = "你的API_Key"

# 可选：使用的模型
ZHIPU_MODEL = "glm-5"

# 可选：分析深度 (quick/normal/detailed)
ANALYSIS_DEPTH = "normal"

# 可选：是否自动保存到 Obsidian
AUTO_SAVE_TO_OBSIDIAN = True

# 可选：Obsidian 笔记保存路径
OBSIDIAN_ANALYSIS_PATH = r"D:\你的Obsidian路径\CF_Analysis"
```

---

## 📁 项目结构

```
CF_Agent/
├── main.py              # 主入口
├── README.md            # 本文档
├── template.cpp         # C++ 代码模板
├── problems/            # 题目文件夹（自动生成）
└── core/                # 核心模块
    ├── __init__.py
    ├── config.py        # 配置文件
    ├── listener.py      # 监听器
    ├── ai_analyzer.py   # AI 分析
    ├── chat_session.py  # 多轮对话
    ├── history.py       # 历史查看
    └── error_analyzer.py # 错误分析 & 复盘
```

---

## 📋 命令速查表

| 命令 | 快捷 | 作用 |
|------|------|------|
| `python main.py` | - | 交互式菜单 |
| `python main.py listen` | `l` | 启动监听器 |
| `python main.py chat` | `c` | 多轮对话 |
| `python main.py history` | `h` | 查看历史 |
| `python main.py error` | `e` | 错误分析 |
| `python main.py review` | `r` | 赛后复盘 |
| `python main.py test` | `t` | 测试 API |

---

## 🗺️ 功能路线图

- [x] 第一阶段：感知与自动化
- [x] 第二阶段：AI 思维链分析
- [x] 第三阶段：错误分析与复盘

---

*Made with ❤️ for competitive programmers*
