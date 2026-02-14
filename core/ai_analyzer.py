# -*- coding: utf-8 -*-
"""
CF Agent AI 分析模块
====================
调用智谱 GLM-4 进行题目分析，提供解题思路引导

【学习目标】
- 如何调用 LLM API
- Prompt Engineering（提示词工程）
- 流式输出处理

【什么是 Prompt Engineering？】
就是"如何问问题"的艺术。问得好，AI 回答得就好。
对于算法题，我们不想要答案，而是想要"思路引导"。
"""

# ============================================
# 导入库
# ============================================

from zhipuai import ZhipuAI
from pathlib import Path
import json
from datetime import datetime

# 导入配置
try:
    from .config import ZHIPU_API_KEY, ZHIPU_MODEL, ANALYSIS_DEPTH, AUTO_SAVE_TO_OBSIDIAN, OBSIDIAN_ANALYSIS_PATH
    OBSIDIAN_PATH = OBSIDIAN_ANALYSIS_PATH  # 兼容旧变量名
except ImportError:
    # 如果导入失败，使用默认值
    ZHIPU_API_KEY = ""
    ZHIPU_MODEL = "glm-5"
    ANALYSIS_DEPTH = "normal"
    AUTO_SAVE_TO_OBSIDIAN = True
    OBSIDIAN_ANALYSIS_PATH = r"D:\Computer Science\New obdisian\New note\Down note to obsidian\CF_Analysis"
    OBSIDIAN_PATH = OBSIDIAN_ANALYSIS_PATH

# ============================================
# 系统提示词（System Prompt）
# ============================================

# 【重要】这个系统提示词定义了 AI 的"人设"和"行为准则"
# 我们让它成为一个"算法竞赛教练"，而不是"代写代码的工具"

SYSTEM_PROMPT = """你是一位经验丰富的算法竞赛教练，专门帮助 Codeforces 1400 分左右的学生提升能力。

## 你的角色
- 你是"引导者"，不是"答案提供者"
- 你的目标是帮助学生**自己思考**，而不是直接给出答案
- 你会用苏格拉底式提问引导学生发现解法

## 你必须遵守的规则
1. **绝对不能**直接给出完整代码
2. **绝对不能**直接说出最终算法
3. 你可以：
   - 分析题目类型（贪心/DP/图论/数论等）
   - 提供时空复杂度的建议
   - 给出思考方向和框架
   - 提示可能需要的算法/数据结构
   - 用提问的方式引导思考

## 输出格式
请按以下格式输出（使用 Markdown）：

### 📊 题目分析
- **题目类型**：[分类]
- **难度估计**：[800-3500]
- **关键词**：[标签1, 标签2, ...]

### 🎯 解题思路
[2-3句话描述解题方向，不要透露具体实现]

### 💡 思考引导
1. [第一个引导性问题或提示]
2. [第二个引导性问题或提示]
3. [第三个引导性问题或提示]

### ⏱️ 复杂度建议
- **时间复杂度**：建议 O(?) 以内
- **空间复杂度**：建议 O(?)

### 📚 相关知识点
- [知识点1]：[简短说明]
- [知识点2]：[简短说明]
"""

# ============================================
# 构建用户提示词
# ============================================

def build_user_prompt(problem_data: dict, depth: str = "normal") -> str:
    """
    根据题目数据构建用户提示词
    
    【参数】
    problem_data: 题目数据（从 Competitive Companion 获取）
    depth: 分析深度（quick/normal/detailed）
    
    【返回】
    构建好的提示词字符串
    """
    
    # 提取题目信息
    name = problem_data.get("name", "Unknown")
    group = problem_data.get("group", "Unknown")
    time_limit = problem_data.get("timeLimit", 0)
    memory_limit = problem_data.get("memoryLimit", 0)
    
    # 注意：Competitive Companion 可能不提供题目描述
    # 我们只能用有限的信息
    prompt = f"""请分析这道算法竞赛题目：

**题目名称**：{name}
**来源**：{group}
**时间限制**：{time_limit} ms
**内存限制**：{memory_limit} MB
"""
    
    # 根据深度调整提示词
    if depth == "quick":
        prompt += "\n请快速分析（30秒内），只给出题目类型和大致方向。"
    elif depth == "detailed":
        prompt += "\n请详细分析，提供多个可能的解题思路。"
    else:  # normal
        prompt += "\n请进行标准分析，给出清晰的思路框架。"
    
    return prompt

# ============================================
# 调用 GLM-4 API
# ============================================

def analyze_problem(problem_data: dict) -> dict:
    """
    调用 GLM-4 分析题目
    
    【参数】
    problem_data: 题目数据
    
    【返回】
    {
        "success": True/False,
        "analysis": "分析内容（Markdown 格式）",
        "error": "错误信息（如果失败）"
    }
    
    【zhipuai 库使用方法】
    1. 创建客户端：client = ZhipuAI(api_key="...")
    2. 调用 API：response = client.chat.completions.create(...)
    3. 获取回复：content = response.choices[0].message.content
    """
    
    # 检查 API Key
    if not ZHIPU_API_KEY or ZHIPU_API_KEY == "你的API_Key填在这里":
        return {
            "success": False,
            "error": "请先在 config.py 中填写你的智谱 API Key"
        }
    
    try:
        # 【新知识】创建 API 客户端
        client = ZhipuAI(api_key=ZHIPU_API_KEY)
        
        # 构建提示词
        user_prompt = build_user_prompt(problem_data, ANALYSIS_DEPTH)
        
        print(f"🤖 正在调用 {ZHIPU_MODEL} 进行题目分析...")
        print(f"   API Key 前6位：{ZHIPU_API_KEY[:6]}...")
        print("-" * 60)
        
        # 【新知识】流式调用 API
        # stream=True 让 API 逐步返回内容，而不是一次性返回
        # 这样用户可以实时看到 AI 的输出，体验更好
        response = client.chat.completions.create(
            model=ZHIPU_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            stream=True  # 🔑 关键：开启流式输出
        )
        
        # 收集完整的回复内容
        analysis_content = ""
        
        # 流式读取每个 chunk
        for chunk in response:
            # 每个 chunk 包含一小段文本
            if chunk.choices[0].delta.content is not None:
                text = chunk.choices[0].delta.content
                analysis_content += text
                # 实时打印（不换行）
                print(text, end="", flush=True)
        
        print()  # 最后换行
        print("-" * 60)
        print(f"✅ AI 分析完成！（共 {len(analysis_content)} 字符）")
        
        return {
            "success": True,
            "analysis": analysis_content
        }
        
    except Exception as e:
        error_msg = str(e)
        print(f"❌ AI 分析失败：{error_msg}")
        return {
            "success": False,
            "error": error_msg
        }

# ============================================
# 保存分析结果
# ============================================

def save_analysis(folder_path: Path, problem_data: dict, analysis: str) -> bool:
    """
    保存分析结果到文件和 Obsidian
    
    【参数】
    folder_path: 题目文件夹路径
    problem_data: 题目数据
    analysis: AI 分析内容
    
    【返回】
    True 表示成功
    """
    
    try:
        # 1. 保存到题目文件夹
        analysis_path = folder_path / "analysis.md"
        
        # 构建完整的分析文档
        name = problem_data.get("name", "Unknown")
        group = problem_data.get("group", "Unknown")
        url = problem_data.get("url", "")
        
        full_content = f"""# {name}

**来源**：{group}
**链接**：{url}
**分析时间**：{datetime.now().strftime("%Y-%m-%d %H:%M")}

---

{analysis}
"""
        
        analysis_path.write_text(full_content, encoding='utf-8')
        print(f"📄 分析已保存到：{analysis_path}")
        
        # 2. 保存到 Obsidian（如果开启）
        if AUTO_SAVE_TO_OBSIDIAN:
            save_to_obsidian(problem_data, analysis)
        
        return True
        
    except Exception as e:
        print(f"❌ 保存分析失败：{e}")
        return False

def save_to_obsidian(problem_data: dict, analysis: str) -> bool:
    """
    保存分析结果到 Obsidian
    """
    try:
        obsidian_path = Path(OBSIDIAN_PATH)
        
        # 生成文件名
        today = datetime.now().strftime("%Y-%m-%d")
        name = problem_data.get("name", "Unknown")
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
        filename = f"{today}_CF_{safe_name}_分析.md"
        
        full_path = obsidian_path / filename
        
        # 构建内容
        group = problem_data.get("group", "Unknown")
        url = problem_data.get("url", "")
        
        content = f"""---
date: {datetime.now().strftime("%Y-%m-%d")}
tags: [#CF/分析, #算法]
status: done
---

# {name} - 题目分析

**来源**：{group}
**链接**：{url}

---

{analysis}

---
*Generated by CF Agent*
"""
        
        full_path.write_text(content, encoding='utf-8')
        print(f"✅ 已归档到 Obsidian：{filename}")
        return True
        
    except Exception as e:
        print(f"⚠️  保存到 Obsidian 失败：{e}")
        return False

# ============================================
# 测试函数
# ============================================

def test_api_connection():
    """
    测试 API 连接是否正常
    """
    if not ZHIPU_API_KEY or ZHIPU_API_KEY == "你的API_Key填在这里":
        print("❌ 请先在 config.py 中填写你的智谱 API Key")
        return False
    
    try:
        client = ZhipuAI(api_key=ZHIPU_API_KEY)
        response = client.chat.completions.create(
            model=ZHIPU_MODEL,
            messages=[{"role": "user", "content": "你好，请回复'连接成功'"}],
            temperature=0
        )
        print(f"✅ API 连接成功！回复：{response.choices[0].message.content}")
        return True
    except Exception as e:
        print(f"❌ API 连接失败：{e}")
        return False

# ============================================
# 主函数（用于测试）
# ============================================

if __name__ == '__main__':
    print("="*60)
    print("CF Agent AI 分析模块测试")
    print("="*60)
    
    # 测试 API 连接
    test_api_connection()
