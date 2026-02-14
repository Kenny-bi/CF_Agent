# -*- coding: utf-8 -*-
"""
CF Agent 配置文件示例
====================
复制此文件为 config.py 并填入你的配置
"""

# ============================================
# 智谱 AI 配置（必填）
# ============================================

# 从 https://open.bigmodel.cn/ 获取
ZHIPU_API_KEY = "你的API_Key填在这里"

# 使用的模型
ZHIPU_MODEL = "glm-5"

# ============================================
# 分析配置（可选）
# ============================================

# 分析深度：quick / normal / detailed
ANALYSIS_DEPTH = "normal"

# ============================================
# Obsidian 归档配置（可选）
# ============================================

# 是否自动保存到 Obsidian
AUTO_SAVE_TO_OBSIDIAN = True

# Obsidian 笔记保存路径
OBSIDIAN_ANALYSIS_PATH = r"D:\你的Obsidian路径\CF_Analysis"
