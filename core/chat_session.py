# -*- coding: utf-8 -*-
"""
CF Agent 多轮对话模块
=====================
管理用户与 AI 的多轮对话，支持追问获取更多提示

【学习目标】
- 如何管理对话历史（messages 列表）
- 多轮对话的上下文保持
- 交互式命令行界面

【多轮对话原理】
LLM API 的 messages 参数是一个列表，包含所有历史消息：
[
  {"role": "system", "content": "系统提示词"},
  {"role": "user", "content": "第一问"},
  {"role": "assistant", "content": "AI 第一答"},
  {"role": "user", "content": "第二问（追问）"},
  {"role": "assistant", "content": "AI 第二答"},
]
每次调用 API 时，把历史消息都传进去，AI 就能理解上下文。
"""

from zhipuai import ZhipuAI
from typing import List, Dict, Optional
from pathlib import Path
import json
from datetime import datetime

# 导入配置
try:
    from .config import ZHIPU_API_KEY, ZHIPU_MODEL
except ImportError:
    ZHIPU_API_KEY = ""
    ZHIPU_MODEL = "glm-5"

# ============================================
# 对话会话类
# ============================================

class ChatSession:
    """
    管理一个多轮对话会话
    
    【属性】
    - messages: 对话历史列表
    - problem_data: 关联的题目数据
    """
    
    def __init__(self, problem_data: dict, system_prompt: str = None):
        """
        初始化对话会话
        
        【参数】
        problem_data: 题目数据
        system_prompt: 系统提示词（可选，默认使用教练提示词）
        """
        self.problem_data = problem_data
        self.problem_name = problem_data.get("name", "Unknown")
        
        # 初始化对话历史
        self.messages: List[Dict] = []
        
        # 添加系统提示词
        if system_prompt:
            self.messages.append({"role": "system", "content": system_prompt})
        else:
            self.messages.append({"role": "system", "content": self._get_default_system_prompt()})
        
        # 创建 API 客户端
        self.client = ZhipuAI(api_key=ZHIPU_API_KEY) if ZHIPU_API_KEY else None
    
    def _get_default_system_prompt(self) -> str:
        """获取默认的系统提示词"""
        return """你是一位经验丰富的算法竞赛教练，专门帮助 Codeforces 1400 分左右的学生提升能力。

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
   - 在学生多次追问后，可以逐步透露更多细节（但仍然不要给完整代码）

## 特殊规则（追问场景）
- 如果学生说"给我更多提示"，你可以提供更具体的思路
- 如果学生说"我还是不懂"，可以换一种方式解释
- 如果学生说"告诉我关键点"，可以指出核心技巧（但仍不给代码）
"""
    
    def add_user_message(self, content: str):
        """添加用户消息"""
        self.messages.append({"role": "user", "content": content})
    
    def add_assistant_message(self, content: str):
        """添加 AI 消息"""
        self.messages.append({"role": "assistant", "content": content})
    
    def chat(self, user_input: str, stream: bool = True) -> str:
        """
        发送消息并获取 AI 回复
        
        【参数】
        user_input: 用户输入
        stream: 是否流式输出
        
        【返回】
        AI 的回复内容
        """
        if not self.client:
            return "❌ 未配置 API Key"
        
        # 添加用户消息到历史
        self.add_user_message(user_input)
        
        try:
            if stream:
                # 流式输出
                response = self.client.chat.completions.create(
                    model=ZHIPU_MODEL,
                    messages=self.messages,
                    temperature=0.7,
                    stream=True
                )
                
                full_content = ""
                for chunk in response:
                    if chunk.choices[0].delta.content is not None:
                        text = chunk.choices[0].delta.content
                        full_content += text
                        print(text, end="", flush=True)
                
                print()  # 换行
                
                # 添加 AI 回复到历史
                self.add_assistant_message(full_content)
                return full_content
                
            else:
                # 非流式输出
                response = self.client.chat.completions.create(
                    model=ZHIPU_MODEL,
                    messages=self.messages,
                    temperature=0.7
                )
                
                content = response.choices[0].message.content
                self.add_assistant_message(content)
                return content
                
        except Exception as e:
            error_msg = f"❌ API 调用失败：{e}"
            print(error_msg)
            return error_msg
    
    def get_history(self) -> List[Dict]:
        """获取对话历史"""
        return self.messages.copy()
    
    def save_history(self, filepath: Path):
        """保存对话历史到文件"""
        data = {
            "problem_name": self.problem_name,
            "problem_data": self.problem_data,
            "messages": self.messages,
            "saved_at": datetime.now().isoformat()
        }
        filepath.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    
    @classmethod
    def load_history(cls, filepath: Path) -> 'ChatSession':
        """从文件加载对话历史"""
        data = json.loads(filepath.read_text(encoding='utf-8'))
        session = cls(data["problem_data"])
        session.messages = data["messages"]
        return session


# ============================================
# 交互式对话函数
# ============================================

def start_interactive_chat(problem_data: dict, initial_analysis: str = None):
    """
    启动交互式对话
    
    【参数】
    problem_data: 题目数据
    initial_analysis: 初始分析（如果已有）
    """
    print("\n" + "="*60)
    print(f"💬 多轮对话模式 - {problem_data.get('name', 'Unknown')}")
    print("="*60)
    print("指令说明：")
    print("  /hint   - 请求更多提示")
    print("  /explain - 让 AI 换种方式解释")
    print("  /key    - 询问关键点")
    print("  /save   - 保存对话历史")
    print("  /quit   - 退出对话")
    print("-"*60)
    
    # 创建会话
    session = ChatSession(problem_data)
    
    # 如果有初始分析，添加到历史
    if initial_analysis:
        # 模拟 AI 已经给出了初始分析
        name = problem_data.get("name", "Unknown")
        group = problem_data.get("group", "Unknown")
        time_limit = problem_data.get("timeLimit", 0)
        memory_limit = problem_data.get("memoryLimit", 0)
        
        initial_prompt = f"""请分析这道算法竞赛题目：

**题目名称**：{name}
**来源**：{group}
**时间限制**：{time_limit} ms
**内存限制**：{memory_limit} MB

请进行标准分析，给出清晰的思路框架。"""
        
        session.add_user_message(initial_prompt)
        session.add_assistant_message(initial_analysis)
        print("\n📝 已加载之前的分析，你可以继续追问。\n")
    
    # 交互循环
    while True:
        try:
            user_input = input("\n🧑 你：").strip()
            
            if not user_input:
                continue
            
            # 处理指令
            if user_input.startswith("/"):
                cmd = user_input.lower()
                
                if cmd == "/quit":
                    print("👋 退出对话模式")
                    break
                    
                elif cmd == "/hint":
                    user_input = "我想到了一些思路，但不太确定。能给我更多提示吗？"
                    
                elif cmd == "/explain":
                    user_input = "我有些地方没听懂，能换一种方式解释吗？"
                    
                elif cmd == "/key":
                    user_input = "这道题的关键点是什么？给我指明方向。"
                    
                elif cmd == "/save":
                    # 保存对话历史
                    folder = Path(__file__).parent / "problems"
                    filename = f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                    filepath = folder / filename
                    session.save_history(filepath)
                    print(f"✅ 对话已保存：{filepath}")
                    continue
                    
                else:
                    print("❓ 未知指令，可用指令：/hint /explain /key /save /quit")
                    continue
            
            # 发送消息
            print("\n🤖 AI：", end="")
            session.chat(user_input, stream=True)
            
        except KeyboardInterrupt:
            print("\n👋 退出对话模式")
            break
        except EOFError:
            print("\n👋 退出对话模式")
            break
    
    return session


# ============================================
# 主函数（测试）
# ============================================

if __name__ == '__main__':
    # 测试多轮对话
    test_problem = {
        "name": "Test Problem",
        "group": "Test Contest",
        "timeLimit": 2000,
        "memoryLimit": 256
    }
    
    start_interactive_chat(test_problem)
