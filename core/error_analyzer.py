# -*- coding: utf-8 -*-
"""
CF Agent 错误分析模块
====================
分析代码错误、赛后复盘、生成总结笔记

【核心功能】
1. 接收代码和错误信息
2. AI 分析错误原因
3. 提供修改建议
4. 生成赛后复盘笔记
5. 归档到 Obsidian

【设计理念】
不是直接帮你改代码，而是：
- 分析你的思维误区
- 指出知识盲点
- 提供学习方向
"""

from zhipuai import ZhipuAI
from pathlib import Path
import json
from datetime import datetime
from typing import Dict, Optional

# 导入配置
try:
    from .config import ZHIPU_API_KEY, ZHIPU_MODEL, OBSIDIAN_ANALYSIS_PATH
except ImportError:
    ZHIPU_API_KEY = ""
    ZHIPU_MODEL = "glm-5"
    OBSIDIAN_ANALYSIS_PATH = r"D:\Computer Science\New obdisian\New note\Down note to obsidian\CF_Analysis"

# ============================================
# 系统提示词
# ============================================

ERROR_ANALYSIS_PROMPT = """你是一位经验丰富的算法竞赛教练，专门帮助 Codeforces 1400 分左右的学生提升能力。

## 你的任务
学生提交了一份代码和错误信息，你需要帮助他分析问题，但**不是直接给出正确代码**。

## 你必须遵守的规则
1. **绝对不能**直接给出完整的正确代码
2. **绝对不能**直接说出"应该改成xxx"
3. 你应该：
   - 分析错误类型（语法错误/逻辑错误/边界条件/溢出等）
   - 指出思维的误区在哪里
   - 引导学生自己发现问题
   - 提供调试思路和方法

## 输出格式

### 🔍 错误类型分析
[判断是什么类型的错误]

### 🧠 思维误区
[分析学生的思维可能在哪里出了问题]

### 💡 调试引导
1. [第一个调试建议]
2. [第二个调试建议]
3. [第三个调试建议]

### 📚 知识点回顾
[如果涉及到特定知识点，简要回顾]

### 🎯 改进方向
[指出需要加强的地方]
"""

REVIEW_PROMPT = """你是一位经验丰富的算法竞赛教练，专门帮助 Codeforces 1400 分左右的学生提升能力。

## 你的任务
学生在比赛后进行复盘，你需要帮助他总结经验教训，提升能力。

## 输出格式

### 📊 题目回顾
[简要回顾题目要点]

### ✅ 做对的地方
[分析学生哪里做得好]

### ❌ 出错的地方
[分析错误原因，思维误区]

### 💡 核心知识点
[这道题考察的核心算法/技巧]

### 📈 提升建议
1. [具体的学习建议]
2. [需要加强的知识点]
3. [推荐的练习题目类型]

### 📝 总结
[一句话总结这道题的收获]
"""


# ============================================
# 错误分析函数
# ============================================

def analyze_error(
    code: str,
    error_info: str,
    problem_data: Optional[Dict] = None,
    problem_analysis: Optional[str] = None
) -> Dict:
    """
    分析代码错误
    
    【参数】
    code: 用户的代码
    error_info: 错误信息（编译错误、运行时错误、WA等）
    problem_data: 题目数据（可选）
    problem_analysis: 之前的 AI 分析（可选）
    
    【返回】
    {
        "success": True/False,
        "analysis": "分析内容",
        "error": "错误信息"
    }
    """
    
    if not ZHIPU_API_KEY:
        return {"success": False, "error": "请先配置 API Key"}
    
    try:
        client = ZhipuAI(api_key=ZHIPU_API_KEY)
        
        # 构建提示词
        user_prompt = f"""请分析我的代码错误：

## 我的代码
```cpp
{code}
```

## 错误信息
{error_info}
"""
        
        # 如果有题目信息，添加进去
        if problem_data:
            user_prompt += f"""
## 题目信息
- 名称：{problem_data.get('name', 'Unknown')}
- 来源：{problem_data.get('group', 'Unknown')}
"""
        
        # 如果有之前的分析，添加进去
        if problem_analysis:
            user_prompt += f"""
## 之前的思路分析
{problem_analysis[:500]}...
"""
        
        print("🤖 正在分析错误...")
        print("-" * 60)
        
        # 流式输出
        response = client.chat.completions.create(
            model=ZHIPU_MODEL,
            messages=[
                {"role": "system", "content": ERROR_ANALYSIS_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            stream=True
        )
        
        analysis = ""
        for chunk in response:
            if chunk.choices[0].delta.content:
                text = chunk.choices[0].delta.content
                analysis += text
                print(text, end="", flush=True)
        
        print()
        print("-" * 60)
        print("✅ 错误分析完成！")
        
        return {"success": True, "analysis": analysis}
        
    except Exception as e:
        return {"success": False, "error": str(e)}


# ============================================
# 赛后复盘函数
# ============================================

def generate_review(
    problem_data: Dict,
    code: str,
    error_analysis: Optional[str] = None,
    solved: bool = False,
    time_spent: str = "",
    notes: str = ""
) -> Dict:
    """
    生成赛后复盘笔记
    
    【参数】
    problem_data: 题目数据
    code: 最终代码
    error_analysis: 错误分析（如果有）
    solved: 是否解决
    time_spent: 花费时间
    notes: 学生的额外笔记
    
    【返回】
    {
        "success": True/False,
        "review": "复盘内容"
    }
    """
    
    if not ZHIPU_API_KEY:
        return {"success": False, "error": "请先配置 API Key"}
    
    try:
        client = ZhipuAI(api_key=ZHIPU_API_KEY)
        
        status = "✅ 已解决" if solved else "❌ 未解决"
        
        user_prompt = f"""请帮我进行赛后复盘：

## 题目信息
- 名称：{problem_data.get('name', 'Unknown')}
- 来源：{problem_data.get('group', 'Unknown')}
- 状态：{status}
- 花费时间：{time_spent or '未记录'}

## 我的代码
```cpp
{code}
```
"""
        
        if error_analysis:
            user_prompt += f"""
## 错误分析
{error_analysis}
"""
        
        if notes:
            user_prompt += f"""
## 我的笔记
{notes}
"""
        
        print("📝 正在生成复盘笔记...")
        print("-" * 60)
        
        response = client.chat.completions.create(
            model=ZHIPU_MODEL,
            messages=[
                {"role": "system", "content": REVIEW_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            stream=True
        )
        
        review = ""
        for chunk in response:
            if chunk.choices[0].delta.content:
                text = chunk.choices[0].delta.content
                review += text
                print(text, end="", flush=True)
        
        print()
        print("-" * 60)
        print("✅ 复盘笔记生成完成！")
        
        return {"success": True, "review": review}
        
    except Exception as e:
        return {"success": False, "error": str(e)}


# ============================================
# 保存复盘笔记到 Obsidian
# ============================================

def save_review_to_obsidian(
    problem_data: Dict,
    code: str,
    review: str,
    error_analysis: Optional[str] = None,
    solved: bool = False
) -> bool:
    """
    保存复盘笔记到 Obsidian
    """
    try:
        obsidian_path = Path(OBSIDIAN_ANALYSIS_PATH)
        
        # 生成文件名
        today = datetime.now().strftime("%Y-%m-%d")
        name = problem_data.get("name", "Unknown")
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
        status = "AC" if solved else "WA"
        filename = f"{today}_CF_{safe_name}_{status}_复盘.md"
        
        full_path = obsidian_path / filename
        
        # 构建内容
        group = problem_data.get("group", "Unknown")
        url = problem_data.get("url", "")
        
        content = f"""---
date: {datetime.now().strftime("%Y-%m-%d")}
tags: [#CF/复盘, #算法]
status: {"done" if solved else "todo"}
---

# {name} - 赛后复盘

**来源**：{group}
**链接**：{url}
**状态**：{"✅ AC" if solved else "❌ WA"}

---

## 📝 复盘总结

{review}

"""
        
        if error_analysis:
            content += f"""## 🔍 错误分析

{error_analysis}

"""
        
        content += f"""## 💻 最终代码

```cpp
{code}
```

---
*Generated by CF Agent*
"""
        
        full_path.write_text(content, encoding='utf-8')
        print(f"✅ 复盘笔记已保存：{filename}")
        return True
        
    except Exception as e:
        print(f"❌ 保存失败：{e}")
        return False


# ============================================
# 交互式错误分析
# ============================================

def start_error_analysis(problem_folder: Path):
    """
    启动交互式错误分析
    
    【参数】
    problem_folder: 题目文件夹路径
    """
    print("\n" + "="*60)
    print("🔍 错误分析模式")
    print("="*60)
    
    # 读取代码
    code_file = problem_folder / "main.cpp"
    if not code_file.exists():
        print("❌ 找不到 main.cpp")
        return
    
    code = code_file.read_text(encoding='utf-8')
    
    # 读取题目信息
    problem_file = problem_folder / "problem.json"
    problem_data = {}
    if problem_file.exists():
        problem_data = json.loads(problem_file.read_text(encoding='utf-8'))
    
    # 读取之前的分析
    analysis_file = problem_folder / "analysis.md"
    problem_analysis = None
    if analysis_file.exists():
        problem_analysis = analysis_file.read_text(encoding='utf-8')
    
    # 获取错误信息
    print("请输入错误信息（输入空行结束）：")
    print("例如：编译错误、Runtime Error、Wrong Answer 等")
    error_lines = []
    while True:
        line = input()
        if not line:
            break
        error_lines.append(line)
    
    error_info = "\n".join(error_lines) if error_lines else "未提供错误信息"
    
    # 分析错误
    result = analyze_error(code, error_info, problem_data, problem_analysis)
    
    if result["success"]:
        # 保存错误分析
        error_file = problem_folder / "error_analysis.md"
        error_file.write_text(result["analysis"], encoding='utf-8')
        print(f"📄 错误分析已保存：{error_file}")
        
        # 询问是否生成复盘
        print("\n是否生成赛后复盘笔记？(y/n)")
        if input().strip().lower() == 'y':
            start_review(problem_folder, code, result["analysis"])


def start_review(problem_folder: Path, code: str = None, error_analysis: str = None):
    """
    启动交互式复盘
    """
    print("\n" + "="*60)
    print("📝 赛后复盘模式")
    print("="*60)
    
    # 读取代码
    if not code:
        code_file = problem_folder / "main.cpp"
        if code_file.exists():
            code = code_file.read_text(encoding='utf-8')
        else:
            code = "// 未找到代码"
    
    # 读取题目信息
    problem_file = problem_folder / "problem.json"
    problem_data = {}
    if problem_file.exists():
        problem_data = json.loads(problem_file.read_text(encoding='utf-8'))
    
    # 获取复盘信息
    print("这道题解决了吗？(y/n)")
    solved = input().strip().lower() == 'y'
    
    print("花费了多少时间？（例如：30分钟）")
    time_spent = input().strip()
    
    print("有什么想记录的笔记吗？（输入空行跳过）")
    notes = input().strip()
    
    # 生成复盘
    result = generate_review(
        problem_data, code, error_analysis,
        solved, time_spent, notes
    )
    
    if result["success"]:
        # 保存到 Obsidian
        save_review_to_obsidian(problem_data, code, result["review"], error_analysis, solved)


# ============================================
# 主函数
# ============================================

if __name__ == '__main__':
    # 测试
    test_code = '''
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    int arr[n];  // 可能的问题
    for(int i = 0; i <= n; i++) {  // 可能的问题
        cin >> arr[i];
    }
    cout << arr[0] << endl;
    return 0;
}
'''
    
    test_error = "Runtime Error on test 3"
    
    result = analyze_error(test_code, test_error)
    print(result)
