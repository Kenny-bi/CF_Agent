# -*- coding: utf-8 -*-
"""
CF_Agent 第三步：监听器 + 文件夹 + 模板生成
============================================
完整功能：
1. 监听浏览器插件发送的题目数据
2. 自动创建文件夹结构：./problems/{比赛名}/{题目名}/
3. 生成 main.cpp（包含题目信息和 C++ 模板）
4. 保存 tests.json（样例输入输出，方便后续测试）

【学习目标】
- 文件读写操作
- 字符串替换（模板填充）
- JSON 文件生成
"""

# ============================================
# 导入库
# ============================================

from flask import Flask, request
import json
from pathlib import Path
import re

# 导入 AI 分析模块（同一目录下用相对导入）
from .ai_analyzer import analyze_problem, save_analysis
from .chat_session import start_interactive_chat

# ============================================
# 全局配置
# ============================================

# 获取 CF_Agent 根目录（main.py 所在目录）
ROOT_DIR = Path(__file__).parent.parent

# 模板文件路径（在根目录）
TEMPLATE_PATH = ROOT_DIR / "template.cpp"

# problems 文件夹路径
PROBLEMS_DIR = ROOT_DIR / "problems"

# ============================================
# Flask 应用
# ============================================

app = Flask(__name__)

# ============================================
# 辅助函数：清理文件名中的非法字符
# ============================================

def sanitize_filename(name: str) -> str:
    """
    清理文件名，移除或替换 Windows/Linux 不允许的字符
    
    【正则表达式解释】
    r'[\\/:*?"<>|]' 匹配所有非法文件名字符
    """
    cleaned = re.sub(r'[\\/:*?"<>|]', '_', name)
    cleaned = cleaned.strip()
    return cleaned

# ============================================
# 辅助函数：简化比赛名称
# ============================================

def simplify_contest_name(group: str) -> str:
    """
    简化比赛名称，避免文件夹层级太深
    
    【示例转换】
    "Codeforces - Codeforces Round 1078 (Div. 2)" → "CF1078"
    "Codeforces - Codeforces Round #1078 (Div. 2)" → "CF1078"
    "Educational Codeforces Round 123" → "Edu123"
    "AtCoder - ABC 123" → "ABC123"
    """
    import re
    
    # 提取数字（比赛编号）
    numbers = re.findall(r'\d+', group)
    round_num = numbers[0] if numbers else "Unknown"
    
    # 判断比赛类型
    if "Educational" in group:
        return f"Edu{round_num}"
    elif "Div. 1" in group and "Div. 2" in group:
        return f"CF{round_num}_Div1+2"
    elif "Div. 1" in group:
        return f"CF{round_num}_D1"
    elif "Div. 2" in group:
        return f"CF{round_num}_D2"
    elif "Div. 3" in group:
        return f"CF{round_num}_D3"
    elif "Div. 4" in group:
        return f"CF{round_num}_D4"
    elif "AtCoder" in group:
        # 提取 ABC/ARC/AGC 等前缀
        match = re.search(r'(ABC|ARC|AGC|AHC)\s*(\d+)', group, re.IGNORECASE)
        if match:
            return f"{match.group(1).upper()}{match.group(2)}"
        return f"AtCoder{round_num}"
    else:
        return f"CF{round_num}"

# ============================================
# 辅助函数：简化题目名称
# ============================================

def simplify_problem_name(name: str) -> str:
    """
    简化题目名称
    
    【示例转换】
    "CF 2194 E" → "2194E"
    "A. Problem Name" → "A"
    "B. Another Problem" → "B"
    """
    # 尝试提取题号（A, B, C... 或数字）
    # 先尝试匹配 "CF 2194 E" 这种格式
    match = re.search(r'CF\s*\d+\s*([A-Z])', name, re.IGNORECASE)
    if match:
        return match.group(1).upper()
    
    # 尝试匹配 "A. xxx" 或 "A - xxx" 格式
    match = re.match(r'^([A-Z])[\.\s\-]', name, re.IGNORECASE)
    if match:
        return match.group(1).upper()
    
    # 尝试匹配纯字母
    match = re.search(r'([A-Z])\b', name, re.IGNORECASE)
    if match:
        return match.group(1).upper()
    
    # 如果都不匹配，用原名（清理非法字符）
    return sanitize_filename(name)[:20]  # 限制长度

# ============================================
# 辅助函数：创建题目文件夹
# ============================================

def create_problem_folder(group: str, problem_name: str) -> Path:
    """
    根据比赛名和题目名创建文件夹结构
    返回创建的文件夹路径
    
    【优化后的结构】
    problems/CF1078_D2/E/
    
    之前的结构（太长）：
    problems/Codeforces - Codeforces Round 1078 (Div. 2)/CF 2194 E/
    """
    # 简化比赛名称和题目名称
    simple_contest = simplify_contest_name(group)
    simple_problem = simplify_problem_name(problem_name)
    
    # 清理非法字符（保险起见）
    safe_contest = sanitize_filename(simple_contest)
    safe_problem = sanitize_filename(simple_problem)
    
    base_path = PROBLEMS_DIR
    problem_path = base_path / safe_contest / safe_problem
    
    problem_path.mkdir(parents=True, exist_ok=True)
    
    return problem_path

# ============================================
# 【新函数】生成 main.cpp
# ============================================

def generate_main_cpp(folder_path: Path, problem_info: dict) -> bool:
    """
    读取模板文件，替换占位符，生成 main.cpp
    
    【参数】
    folder_path: 题目文件夹路径
    problem_info: 包含题目信息的字典
    
    【返回】
    True 表示成功，False 表示失败
    
    【字符串替换方法】
    Python 的 str.replace(old, new) 方法可以把字符串中的 old 替换成 new
    例如："Hello {{NAME}}".replace("{{NAME}}", "World") → "Hello World"
    """
    
    try:
        # 检查模板文件是否存在
        if not TEMPLATE_PATH.exists():
            print(f"⚠️  模板文件不存在：{TEMPLATE_PATH}")
            # 如果模板不存在，创建一个基础的 main.cpp
            create_basic_main_cpp(folder_path, problem_info)
            return True
        
        # 【新知识】读取文件内容
        # Path.read_text(encoding='utf-8') 会读取文件全部内容并返回字符串
        # 比传统的 open().read() 更简洁
        template_content = TEMPLATE_PATH.read_text(encoding='utf-8')
        
        # 替换占位符
        # 占位符格式：{{PROBLEM_NAME}}, {{CONTEST_NAME}} 等
        content = template_content
        content = content.replace("{{PROBLEM_NAME}}", problem_info.get("name", "Unknown"))
        content = content.replace("{{CONTEST_NAME}}", problem_info.get("group", "Unknown"))
        content = content.replace("{{URL}}", problem_info.get("url", ""))
        content = content.replace("{{TIME_LIMIT}}", str(problem_info.get("timeLimit", 0)))
        content = content.replace("{{MEMORY_LIMIT}}", str(problem_info.get("memoryLimit", 0)))
        
        # 【新知识】写入文件
        # Path.write_text(content, encoding='utf-8') 会把字符串写入文件
        # 如果文件不存在会自动创建，如果存在会覆盖
        output_path = folder_path / "main.cpp"
        output_path.write_text(content, encoding='utf-8')
        
        print(f"📄 main.cpp 生成成功")
        return True
        
    except Exception as e:
        print(f"❌ 生成 main.cpp 失败：{e}")
        return False

# ============================================
# 备用函数：创建基础 main.cpp（当模板不存在时）
# ============================================

def create_basic_main_cpp(folder_path: Path, problem_info: dict):
    """
    当模板文件不存在时，创建一个基础的 main.cpp
    """
    name = problem_info.get("name", "Unknown")
    group = problem_info.get("group", "Unknown")
    url = problem_info.get("url", "")
    time_limit = problem_info.get("timeLimit", 0)
    memory_limit = problem_info.get("memoryLimit", 0)
    
    basic_content = f'''/*
 * 题目：{name}
 * 比赛：{group}
 * 链接：{url}
 * 时间限制：{time_limit} ms
 * 内存限制：{memory_limit} MB
 */

#include <bits/stdc++.h>
using namespace std;

int main() {{
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    
    // TODO: 写你的代码
    
    return 0;
}}
'''
    output_path = folder_path / "main.cpp"
    output_path.write_text(basic_content, encoding='utf-8')
    print(f"📄 main.cpp 生成成功（基础模板）")

# ============================================
# 【新函数】保存样例数据
# ============================================

def save_tests(folder_path: Path, tests: list) -> bool:
    """
    把样例数据保存为 tests.json 文件
    
    【参数】
    folder_path: 题目文件夹路径
    tests: 样例列表，格式为 [{"input": "...", "output": "..."}, ...]
    
    【返回】
    True 表示成功，False 表示失败
    
    【JSON 文件的作用】
    保存样例数据后，我们可以写一个测试脚本：
    1. 读取 main.cpp 编译运行
    2. 把 tests.json 中的 input 喂给程序
    3. 对比程序输出和 expected output
    4. 判断答案是否正确
    """
    
    try:
        output_path = folder_path / "tests.json"
        
        # json.dump 把 Python 对象转成 JSON 字符串并写入文件
        # indent=2 让 JSON 文件有缩进，方便人类阅读
        # ensure_ascii=False 保留中文字符（不转义成 \uXXXX）
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(tests, f, indent=2, ensure_ascii=False)
        
        print(f"📊 tests.json 保存成功（{len(tests)} 个样例）")
        return True
        
    except Exception as e:
        print(f"❌ 保存 tests.json 失败：{e}")
        return False

# ============================================
# 【新函数】生成题目信息文件（可选）
# ============================================

def save_problem_info(folder_path: Path, problem_info: dict) -> bool:
    """
    保存完整的题目信息到 problem.json
    方便后续查看或处理
    """
    try:
        output_path = folder_path / "problem.json"
        
        # 移除 tests 字段（因为已经单独保存了）
        info_to_save = {k: v for k, v in problem_info.items() if k != "tests"}
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(info_to_save, f, indent=2, ensure_ascii=False)
        
        print(f"📋 problem.json 保存成功")
        return True
        
    except Exception as e:
        print(f"❌ 保存 problem.json 失败：{e}")
        return False

# ============================================
# 路由：处理收到的题目数据
# ============================================

@app.route('/', methods=['POST'])
def receive_problem():
    """
    接收题目数据，创建文件夹，生成文件
    """
    
    data = request.json
    
    # 提取关键字段
    group = data.get("group", "Unknown Contest")
    name = data.get("name", "Unknown Problem")
    url = data.get("url", "")
    time_limit = data.get("timeLimit", 0)
    memory_limit = data.get("memoryLimit", 0)
    tests = data.get("tests", [])
    
    # 打印收到的信息
    print("\n" + "="*60)
    print("🎉 收到新题目数据！")
    print("="*60)
    print(f"📌 比赛：{group}")
    print(f"📝 题目：{name}")
    print(f"⏱️  时间限制：{time_limit} ms")
    print(f"💾 内存限制：{memory_limit} MB")
    print(f"📊 样例数量：{len(tests)} 个")
    
    # ========================================
    # 步骤 1：创建文件夹
    # ========================================
    try:
        folder_path = create_problem_folder(group, name)
        print(f"✅ 文件夹创建成功：{folder_path}")
    except Exception as e:
        print(f"❌ 创建文件夹失败：{e}")
        return {"status": "error", "message": str(e)}
    
    # ========================================
    # 步骤 2：生成 main.cpp
    # ========================================
    generate_main_cpp(folder_path, data)
    
    # ========================================
    # 步骤 3：保存样例数据
    # ========================================
    save_tests(folder_path, tests)
    
    # ========================================
    # 步骤 4：保存题目信息（可选）
    # ========================================
    save_problem_info(folder_path, data)
    
    # ========================================
    # 步骤 5：AI 分析（新增！）
    # ========================================
    print("\n🤖 开始 AI 思维链分析...")
    ai_result = analyze_problem(data)
    
    if ai_result["success"]:
        # 保存分析结果
        save_analysis(folder_path, data, ai_result["analysis"])
        print("✅ AI 分析已完成并保存！")
        
        # 询问是否进入对话模式
        print("\n" + "="*60)
        print("💬 想要继续追问 AI 获取更多提示吗？")
        print("   输入 'chat' 进入对话模式，或按 Enter 跳过")
        print("="*60)
    else:
        print(f"⚠️  AI 分析跳过：{ai_result.get('error', '未知错误')}")
    
    # 返回成功响应
    print("-"*60)
    print(f"🚀 所有文件生成完毕！")
    
    return {
        "status": "success",
        "message": f"文件已生成：{folder_path}",
        "path": str(folder_path),
        "files": ["main.cpp", "tests.json", "problem.json"]
    }

# ============================================
# 启动服务器
# ============================================

if __name__ == '__main__':
    print("🚀 CF Agent 监听器启动中...")
    print("📡 正在监听端口: 10042")
    print("📁 文件夹结构：./problems/{比赛名}/{题目名}/")
    print("📄 生成文件：main.cpp, tests.json, problem.json")
    print("💡 请在浏览器中打开 Codeforces 题目，点击插件按钮")
    print("-" * 60)
    
    app.run(host='0.0.0.0', port=10042, debug=True)
