"""
Project core configuration file
Modify this file to configure all API information
"""

from __future__ import annotations

# ==================== LLM Configuration (Text LLM) ====================
# Supports any API with OpenAI-compatible format, such as Alibaba Cloud Bailian, OpenAI, Claude, etc.
LLM_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
LLM_API_KEY = "sk-1d77582efa8e4f0b938e97f751ad9b73"
LLM_MODEL = "qwen-plus"  # Or other models like "gpt-4o", "qwen-max", etc.
LLM_MAX_TOKENS = 4096    # Maximum generated tokens, adjust as needed

# ==================== VLLM Configuration (Vision/Multimodal LLM) ====================
# Used for image generation, image understanding, video generation and other multimodal tasks
VLLM_BASE_URL = "https://dashscope.aliyuncs.com/api/v1"
VLLM_API_KEY = "sk-1d77582efa8e4f0b938e97f751ad9b73"

# Image generation model
VLLM_IMAGE_MODEL = "qwen-image-2.0-pro"  # Or "qwen-image-edit-max", etc.

# Video generation model
VLLM_VIDEO_MODEL = "wan2.6-r2v"  # Or "wan2.6-r2v-flash" (faster but no audio)

# Video generation parameters
VIDEO_SIZE = "1280*720"  # Options: "1280*720", "1920*1080", "720*1280", "1080*1920"
VIDEO_DURATION = 5  # Video duration (seconds)
VIDEO_SHOT_TYPE = "multi"  # "multi" means multi-shot
VIDEO_AUDIO = True  # Whether to generate audio
VIDEO_WATERMARK = False  # Whether to add watermark

# ==================== Web Search Configuration ====================
# Configuration for web search functionality
# Supports OpenAI's web_search tool or other search providers

# OpenAI web search model (requires OpenAI API key with web search capability)
WEB_SEARCH_MODEL = "gpt-4o-search-preview"  # Or "gpt-4o-mini-search-preview"

# DashScope configuration for search (China-friendly, no VPN needed)
# Get API Key from https://bailian.console.aliyun.com
DASHSCOPE_API_KEY = ""
DASHSCOPE_MODEL = "qwen-plus"  # Or "qwen-max" (stronger but more expensive)

# Search configuration
SEARCH_ENABLE_SOURCE = True  # Whether to return search sources
SEARCH_FRESHNESS_DAYS = 7    # Content freshness (days)
SEARCH_MAX_RESULTS = 10      # Maximum number of search results

# ==================== Application Configuration ====================
DEBUG = True
OUTPUT_DIR = "outputs"
REQUEST_TIMEOUT = 300  # Request timeout (seconds)
VIDEO_POLL_INTERVAL = 15  # Video task polling interval (seconds)
VIDEO_MAX_POLL_TIME = 600  # Video task maximum polling time (seconds)
