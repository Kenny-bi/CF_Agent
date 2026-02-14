# -*- coding: utf-8 -*-
"""
CF Agent 主入口
===============
统一入口，方便启动各种功能

【使用方法】
python main.py          # 启动监听器（默认）
python main.py chat     # 启动对话模式
python main.py history  # 启动历史查看器
python main.py test     # 测试 API 连接
"""

import sys
from pathlib import Path

# ============================================
# 主菜单
# ============================================

def show_menu():
    """显示主菜单"""
    print("\n" + "="*60)
    print("🤖 CF Agent - Codeforces 算法竞赛助手")
    print("="*60)
    print("")
    print("  1. 🚀 启动监听器    - 接收浏览器题目数据")
    print("  2. 💬 多轮对话      - 与 AI 讨论题目")
    print("  3. 📚 分析历史      - 查看历史分析记录")
    print("  4. 🔍 错误分析      - 分析代码错误原因")
    print("  5. 📝 赛后复盘      - 生成复盘总结笔记")
    print("  6. 🔌 测试 API      - 测试智谱 AI 连接")
    print("  7. ❌ 退出")
    print("")
    print("-"*60)


def start_listener():
    """启动监听器"""
    from core.listener import app
    print("🚀 CF Agent 监听器启动中...")
    print("📡 正在监听端口: 10042")
    print("💡 请在浏览器中打开 Codeforces 题目，点击插件按钮")
    print("-" * 60)
    app.run(host='0.0.0.0', port=10042, debug=False)


def start_chat():
    """启动对话模式"""
    from core.chat_session import start_interactive_chat
    from core.history import AnalysisHistory
    
    # 先让用户选择一道题
    history = AnalysisHistory()
    records = history.get_all_records()
    
    if not records:
        print("❌ 暂无分析记录，请先通过监听器接收题目")
        return
    
    print("\n选择一道题目进入对话：")
    for i, record in enumerate(records[:10], 1):
        name = record.path.stem
        print(f"  {i}. {name}")
    
    try:
        choice = int(input("\n请输入编号：")) - 1
        if 0 <= choice < len(records):
            # 读取题目信息
            record = records[choice]
            if record.source == "local":
                problem_file = record.path.parent / "problem.json"
                if problem_file.exists():
                    import json
                    problem_data = json.loads(problem_file.read_text(encoding='utf-8'))
                    start_interactive_chat(problem_data, record.content)
                else:
                    print("❌ 找不到题目信息文件")
            else:
                # Obsidian 笔记，只能用基本对话
                start_interactive_chat({"name": record.path.stem}, record.content)
        else:
            print("❌ 无效的编号")
    except ValueError:
        print("❌ 请输入数字")


def start_history():
    """启动历史查看器"""
    from core.history import start_history_viewer
    start_history_viewer()


def start_error_analysis():
    """启动错误分析"""
    from core.error_analyzer import start_error_analysis
    from pathlib import Path
    
    # 列出已有的题目
    problems_dir = Path(__file__).parent / "problems"
    if not problems_dir.exists():
        print("❌ 暂无题目记录")
        return
    
    contests = list(problems_dir.iterdir())
    if not contests:
        print("❌ 暂无题目记录")
        return
    
    print("\n选择一道题目进行分析：")
    problem_folders = []
    for contest in contests:
        if contest.is_dir():
            for problem in contest.iterdir():
                if problem.is_dir():
                    problem_folders.append(problem)
                    print(f"  {len(problem_folders)}. {contest.name}/{problem.name}")
    
    if not problem_folders:
        print("❌ 暂无题目记录")
        return
    
    try:
        choice = int(input("\n请输入编号：")) - 1
        if 0 <= choice < len(problem_folders):
            start_error_analysis(problem_folders[choice])
        else:
            print("❌ 无效的编号")
    except ValueError:
        print("❌ 请输入数字")


def start_review():
    """启动赛后复盘"""
    from core.error_analyzer import start_review
    from pathlib import Path
    
    # 列出已有的题目
    problems_dir = Path(__file__).parent / "problems"
    if not problems_dir.exists():
        print("❌ 暂无题目记录")
        return
    
    contests = list(problems_dir.iterdir())
    if not contests:
        print("❌ 暂无题目记录")
        return
    
    print("\n选择一道题目进行复盘：")
    problem_folders = []
    for contest in contests:
        if contest.is_dir():
            for problem in contest.iterdir():
                if problem.is_dir():
                    problem_folders.append(problem)
                    print(f"  {len(problem_folders)}. {contest.name}/{problem.name}")
    
    if not problem_folders:
        print("❌ 暂无题目记录")
        return
    
    try:
        choice = int(input("\n请输入编号：")) - 1
        if 0 <= choice < len(problem_folders):
            start_review(problem_folders[choice])
        else:
            print("❌ 无效的编号")
    except ValueError:
        print("❌ 请输入数字")


def test_api():
    """测试 API 连接"""
    from core.ai_analyzer import test_api_connection
    test_api_connection()


# ============================================
# 命令行入口
# ============================================

def main():
    # 如果有命令行参数，直接执行对应功能
    if len(sys.argv) > 1:
        cmd = sys.argv[1].lower()
        
        if cmd in ["listen", "listener", "l"]:
            start_listener()
        elif cmd in ["chat", "c"]:
            start_chat()
        elif cmd in ["history", "h"]:
            start_history()
        elif cmd in ["error", "e"]:
            start_error_analysis()
        elif cmd in ["review", "r"]:
            start_review()
        elif cmd in ["test", "t"]:
            test_api()
        else:
            print(f"❌ 未知命令：{cmd}")
            print("可用命令：listen, chat, history, error, review, test")
        return
    
    # 交互式菜单
    while True:
        show_menu()
        choice = input("请选择功能 (1-5)：").strip()
        
        if choice == "1":
            start_listener()
        elif choice == "2":
            start_chat()
        elif choice == "3":
            start_history()
        elif choice == "4":
            start_error_analysis()
        elif choice == "5":
            start_review()
        elif choice == "6":
            test_api()
        elif choice == "7":
            print("👋 再见！")
            break
        else:
            print("❌ 无效的选择")


if __name__ == '__main__':
    main()
