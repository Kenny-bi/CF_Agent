# -*- coding: utf-8 -*-
"""
CF Agent 分析历史模块
====================
查看和管理所有分析过的题目记录

【功能】
- 列出所有分析过的题目
- 查看指定题目的分析内容
- 搜索历史分析
- 统计信息
"""

from pathlib import Path
import json
from datetime import datetime
from typing import List, Dict, Optional

# Obsidian 分析笔记路径
try:
    from .config import OBSIDIAN_ANALYSIS_PATH
except ImportError:
    OBSIDIAN_ANALYSIS_PATH = r"D:\Computer Science\New obdisian\New note\Down note to obsidian\CF_Analysis"

# 本地 problems 文件夹（在 CF_Agent 根目录下）
PROBLEMS_PATH = Path(__file__).parent.parent / "problems"


# ============================================
# 分析记录类
# ============================================

class AnalysisRecord:
    """单个分析记录"""
    
    def __init__(self, path: Path, source: str = "local"):
        self.path = path
        self.source = source  # "local" 或 "obsidian"
        self._metadata = None
    
    @property
    def exists(self) -> bool:
        return self.path.exists()
    
    @property
    def content(self) -> str:
        if self.exists:
            return self.path.read_text(encoding='utf-8')
        return ""
    
    @property
    def modified_time(self) -> datetime:
        if self.exists:
            return datetime.fromtimestamp(self.path.stat().st_mtime)
        return datetime.min
    
    def __str__(self):
        return f"{self.path.name} ({self.source})"


# ============================================
# 历史管理类
# ============================================

class AnalysisHistory:
    """管理所有分析历史"""
    
    def __init__(self):
        self.obsidian_path = Path(OBSIDIAN_ANALYSIS_PATH)
        self.local_path = PROBLEMS_PATH
    
    def get_all_records(self) -> List[AnalysisRecord]:
        """获取所有分析记录"""
        records = []
        
        # 1. 从 Obsidian 获取
        if self.obsidian_path.exists():
            for f in self.obsidian_path.glob("*.md"):
                if f.name != "README.md":
                    records.append(AnalysisRecord(f, "obsidian"))
        
        # 2. 从本地 problems 文件夹获取
        if self.local_path.exists():
            for contest_dir in self.local_path.iterdir():
                if contest_dir.is_dir():
                    for problem_dir in contest_dir.iterdir():
                        if problem_dir.is_dir():
                            analysis_file = problem_dir / "analysis.md"
                            if analysis_file.exists():
                                records.append(AnalysisRecord(analysis_file, "local"))
        
        # 按修改时间排序（最新的在前）
        records.sort(key=lambda r: r.modified_time, reverse=True)
        return records
    
    def list_records(self, limit: int = 20) -> None:
        """打印所有记录列表"""
        records = self.get_all_records()
        
        print("\n" + "="*60)
        print(f"📚 分析历史（共 {len(records)} 条记录）")
        print("="*60)
        
        if not records:
            print("暂无分析记录")
            return
        
        for i, record in enumerate(records[:limit], 1):
            time_str = record.modified_time.strftime("%Y-%m-%d %H:%M")
            source_icon = "📖" if record.source == "obsidian" else "📁"
            
            # 从文件名提取题目信息
            name = record.path.stem
            if record.source == "local":
                # 本地路径：problems/CF1078_D2/E/analysis.md
                contest = record.path.parent.parent.name
                problem = record.path.parent.name
                name = f"{contest}/{problem}"
            
            print(f"{i:2}. {source_icon} [{time_str}] {name}")
        
        if len(records) > limit:
            print(f"\n... 还有 {len(records) - limit} 条记录")
    
    def search(self, keyword: str) -> List[AnalysisRecord]:
        """搜索包含关键词的记录"""
        records = self.get_all_records()
        results = []
        
        for record in records:
            if keyword.lower() in record.content.lower():
                results.append(record)
        
        return results
    
    def view_record(self, index: int) -> None:
        """查看指定索引的记录"""
        records = self.get_all_records()
        
        if 0 <= index < len(records):
            record = records[index]
            print("\n" + "="*60)
            print(f"📄 {record.path.name}")
            print(f"📍 路径：{record.path}")
            print(f"📅 时间：{record.modified_time.strftime('%Y-%m-%d %H:%M')}")
            print("="*60)
            print(record.content)
        else:
            print("❌ 无效的索引")
    
    def get_stats(self) -> Dict:
        """获取统计信息"""
        records = self.get_all_records()
        
        stats = {
            "total": len(records),
            "obsidian": sum(1 for r in records if r.source == "obsidian"),
            "local": sum(1 for r in records if r.source == "local"),
            "recent": []
        }
        
        # 最近 5 条
        for record in records[:5]:
            stats["recent"].append({
                "name": record.path.stem,
                "time": record.modified_time.strftime("%Y-%m-%d %H:%M")
            })
        
        return stats


# ============================================
# 交互式历史查看
# ============================================

def start_history_viewer():
    """启动交互式历史查看器"""
    history = AnalysisHistory()
    
    print("\n" + "="*60)
    print("📚 CF Agent 分析历史查看器")
    print("="*60)
    print("指令说明：")
    print("  list       - 列出所有记录")
    print("  view <编号> - 查看指定记录")
    print("  search <词> - 搜索记录")
    print("  stats      - 查看统计")
    print("  quit       - 退出")
    print("-"*60)
    
    while True:
        try:
            user_input = input("\n📚 历史查看器 > ").strip()
            
            if not user_input:
                continue
            
            parts = user_input.split(maxsplit=1)
            cmd = parts[0].lower()
            arg = parts[1] if len(parts) > 1 else ""
            
            if cmd == "quit" or cmd == "exit":
                print("👋 退出历史查看器")
                break
            
            elif cmd == "list":
                history.list_records()
            
            elif cmd == "view":
                if arg.isdigit():
                    history.view_record(int(arg) - 1)
                else:
                    print("用法：view <编号>")
            
            elif cmd == "search":
                if arg:
                    results = history.search(arg)
                    print(f"\n🔍 搜索 '{arg}' 找到 {len(results)} 条记录")
                    for i, r in enumerate(results[:10], 1):
                        print(f"  {i}. {r.path.stem}")
                else:
                    print("用法：search <关键词>")
            
            elif cmd == "stats":
                stats = history.get_stats()
                print("\n📊 统计信息")
                print(f"  总记录数：{stats['total']}")
                print(f"  Obsidian：{stats['obsidian']}")
                print(f"  本地：{stats['local']}")
                print("\n最近记录：")
                for r in stats['recent']:
                    print(f"  • {r['name']} ({r['time']})")
            
            else:
                print("❓ 未知指令，可用指令：list / view / search / stats / quit")
        
        except KeyboardInterrupt:
            print("\n👋 退出历史查看器")
            break


# ============================================
# 主函数
# ============================================

if __name__ == '__main__':
    start_history_viewer()
