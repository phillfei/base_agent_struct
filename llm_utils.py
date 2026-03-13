"""
LLM calling utility module
Unified encapsulation of LangChain and VLLM calling methods
Supports text LLM, image generation, video generation, etc.
"""

from __future__ import annotations

import os
import json
import base64
import mimetypes
import time
import requests
from typing import Type, TypeVar, Optional, List, Dict, Any, Union
from pathlib import Path

from langchain_openai import ChatOpenAI
from pydantic import BaseModel
import config

T = TypeVar("T", bound=BaseModel)


# ==================== LLM Utility Functions ====================

def get_llm(
    model: Optional[str] = None,
    base_url: Optional[str] = None,
    api_key: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
) -> ChatOpenAI:
    """
    Get LangChain ChatOpenAI instance
    
    Args:
        model: Model name, defaults to config.LLM_MODEL
        base_url: API base URL
        api_key: API key
        temperature: Temperature parameter
        max_tokens: Maximum generated tokens, defaults to config.LLM_MAX_TOKENS
    
    Returns:
        ChatOpenAI instance
    """
    return ChatOpenAI(
        model=model or config.LLM_MODEL,
        api_key=api_key or config.LLM_API_KEY,
        base_url=base_url or config.LLM_BASE_URL,
        temperature=temperature,
        max_tokens=max_tokens or config.LLM_MAX_TOKENS,
    )


def call_structured_llm(
    schema: Type[T],
    system_prompt: str,
    user_content: str,
    model: Optional[str] = None,
    temperature: float = 0.7,
    base_url: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Optional[T]:
    """
    Call LLM with fixed JSON format
    
    This function is used for "fixed JSON mode", forcing LLM to output JSON in specified Schema.
    API requires the prompt to contain "json" keyword; if not present, it will be added automatically.
    
    Use cases:
    - Need structured, parseable output
    - Output fields need strict definition
    - Downstream processes depend on specific fields
    
    Args:
        schema: Pydantic BaseModel subclass defining output structure
        system_prompt: System prompt (should include JSON format description and field requirements)
        user_content: User content
        model: Model name
        temperature: Temperature parameter
        base_url: API base URL
        api_key: API key
    
    Returns:
        Parsed schema instance, returns None on failure
    """
    llm = get_llm(
        model=model, 
        temperature=temperature,
        base_url=base_url,
        api_key=api_key,
    )
    
    # Ensure prompt contains "json" keyword (required by API)
    if "json" not in system_prompt.lower():
        system_prompt += "\n\nYou must output results in JSON format."
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]
    
    try:
        structured_model = llm.with_structured_output(
            schema,
            method="json_mode",
            include_raw=True,
        )
        result = structured_model.invoke(messages)
        
        # result is dict, contains 'parsed' and 'raw'
        if isinstance(result, dict) and 'parsed' in result:
            parsed = result['parsed']
            if isinstance(parsed, schema):
                return parsed
        # Direct return case
        if isinstance(result, schema):
            return result
        return None
    except Exception as e:
        if config.DEBUG:
            print(f"[LLM Error] {e}")
        return None


def call_chat_llm(
    system_prompt: str,
    user_content: str,
    model: Optional[str] = None,
    temperature: float = 0.7,
    base_url: Optional[str] = None,
    api_key: Optional[str] = None,
) -> str:
    """
    Call regular conversational LLM, returns text
    
    Args:
        system_prompt: System prompt
        user_content: User content
        model: Model name
        temperature: Temperature parameter
        base_url: API base URL
        api_key: API key
    
    Returns:
        Generated text content
    """
    llm = get_llm(
        model=model, 
        temperature=temperature,
        base_url=base_url,
        api_key=api_key,
    )
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]
    
    try:
        response = llm.invoke(messages)
        return response.content if hasattr(response, 'content') else str(response)
    except Exception as e:
        if config.DEBUG:
            print(f"[LLM Error] {e}")
        return ""


# ==================== VLLM / Multimodal Utility Functions ====================

def encode_image_to_base64(image_path: str) -> Optional[str]:
    """
    Convert image to base64 encoding
    
    Format: data:{mime_type};base64,{base64_data}
    
    Args:
        image_path: Image file path
    
    Returns:
        Base64 encoded string, returns None on failure
    """
    try:
        mime_type, _ = mimetypes.guess_type(image_path)
        if not mime_type or not mime_type.startswith("image/"):
            if config.DEBUG:
                print(f"[Image Error] Unsupported image format: {image_path}")
            return None
        
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
        return f"data:{mime_type};base64,{encoded_string}"
    except IOError as e:
        if config.DEBUG:
            print(f"[Image Error] File read error: {e}")
        return None


def download_image(url: str, output_dir: Optional[str] = None, filename: Optional[str] = None) -> Optional[str]:
    """
    Download image to local
    
    Args:
        url: Image URL
        output_dir: Output directory, defaults to config.OUTPUT_DIR
        filename: Specified filename
    
    Returns:
        Local file path, returns None on failure
    """
    try:
        output_dir = output_dir or config.OUTPUT_DIR
        os.makedirs(output_dir, exist_ok=True)
        
        if filename is None:
            import uuid
            filename = f"image_{uuid.uuid4().hex[:8]}.png"
        
        response = requests.get(url, timeout=60)
        # response.raise_for_status()
        
        filepath = os.path.join(output_dir, filename)
        with open(filepath, "wb") as f:
            f.write(response.content)
        
        return filepath
    except Exception as e:
        if config.DEBUG:
            print(f"[Download Error] {e}")
        return None


def download_video(url: str, output_dir: Optional[str] = None, filename: Optional[str] = None) -> Optional[str]:
    """
    Download video to local
    
    Args:
        url: Video URL
        output_dir: Output directory
        filename: Specified filename
    
    Returns:
        Local file path, returns None on failure
    """
    try:
        output_dir = output_dir or config.OUTPUT_DIR
        os.makedirs(output_dir, exist_ok=True)
        
        if filename is None:
            import uuid
            filename = f"video_{uuid.uuid4().hex[:8]}.mp4"
        
        response = requests.get(url, timeout=120, stream=True)
        response.raise_for_status()
        
        filepath = os.path.join(output_dir, filename)
        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        return filepath
    except Exception as e:
        if config.DEBUG:
            print(f"[Download Error] {e}")
        return None


# ==================== Image Generation VLLM ====================

def generate_image(
    prompt: str,
    model: Optional[str] = None,
    size: str = "1024*1024",
    n: int = 1,
    reference_images: Optional[List[str]] = None,
    output_dir: Optional[str] = None,
) -> List[str]:
    """
    Call VLLM to generate image
    
    Args:
        prompt: Image generation prompt
        model: Model name
        size: Image size, e.g. "1024*1024", "2048*2048"
        n: Number of images to generate
        reference_images: List of reference image paths (optional)
        output_dir: Output directory
    
    Returns:
        List of generated image local paths
    """
    try:
        from dashscope import MultiModalConversation
        
        model = model or config.VLLM_IMAGE_MODEL
        output_dir = output_dir or config.OUTPUT_DIR
        os.makedirs(output_dir, exist_ok=True)
        
        # Build message
        content = [{"text": prompt}]
        
        # Add reference images
        if reference_images:
            for img_path in reference_images:
                base64_img = encode_image_to_base64(img_path)
                if base64_img:
                    content.insert(0, {"image": base64_img})
        
        messages = [{"role": "user", "content": content}]
        
        # Call API
        response = MultiModalConversation.call(
            api_key=config.VLLM_API_KEY,
            model=model,
            messages=messages,
            stream=False,
            n=n,
            watermark=config.VIDEO_WATERMARK,
            size=size,
        )
        # Parse response and download images
        # Note: Text-to-image and image-to-image return completely different formats
        # Text-to-image: response.output.results[0].url
        # Image-to-image: response.output.choices[0].message.content[0]['image']
        image_paths = []
        
        if config.DEBUG:
            print(f"[Image Gen] Response: {response}")
        
        if response and response.output:
            output = response.output
            
            # Case 1: Text-to-image format (results array)
            if 'results' in output.keys():
                for i, result in enumerate(output.results):
                    if isinstance(result, dict) and result.get('url'):
                        image_url = result['url']
                        filename = f"generated_{int(time.time())}_{i}.png"
                        local_path = download_image(image_url, output_dir, filename)
                        if local_path:
                            image_paths.append(local_path)
                            if config.DEBUG:
                                print(f"[Image Gen] Downloaded from results[{i}]: {local_path}")
            
            # Case 2: Image-to-image/edit format (choices array)
            elif 'choices' in output.keys():
                # try:
                content_list = output.choices[0].message.content
                for i, item in enumerate(content_list):
                    if isinstance(item, dict):
                        # Image-to-image uses 'image' key
                        image_url = item['image']
                        # if image_url:
                        filename = f"generated_{int(time.time())}_{i}.png"
                        local_path = download_image(image_url, output_dir, filename)
                        if local_path:
                            image_paths.append(local_path)
                            if config.DEBUG:
                                print(f"[Image Gen] Downloaded from choices[{i}]: {local_path}")
                # except (AttributeError, IndexError) as e:
                #     if config.DEBUG:
                #         print(f"[Image Gen] Parse choices error: {e}")
        
        if config.DEBUG:
            print(f"[Image Gen] Total generated: {len(image_paths)}")
        
        return image_paths
        
    except Exception as e:
        if config.DEBUG:
            print(f"[Image Generation Error] {e}")
        return []


# ==================== Video Generation VLLM ====================

def submit_video_generation(
    prompt: str,
    reference_urls: Optional[List[str]] = None,
    model: Optional[str] = None,
    size: Optional[str] = None,
    duration: Optional[int] = None,
    audio: Optional[bool] = None,
) -> Optional[str]:
    """
    Submit video generation task (async)
    
    Args:
        prompt: Video generation prompt
        reference_urls: List of reference resource URLs
        model: Model name
        size: Video size
        duration: Video duration
        audio: Whether to generate audio
    
    Returns:
        Task ID, returns None on failure
    """
    try:
        headers = {
            "Authorization": f"Bearer {config.VLLM_API_KEY}",
            "Content-Type": "application/json",
            "X-DashScope-Async": "enable",
        }
        
        payload = {
            "model": model or config.VLLM_VIDEO_MODEL,
            "input": {
                "prompt": prompt,
            },
            "parameters": {
                "size": size or config.VIDEO_SIZE,
                "duration": duration or config.VIDEO_DURATION,
                "audio": audio if audio is not None else config.VIDEO_AUDIO,
                "shot_type": config.VIDEO_SHOT_TYPE,
                "watermark": config.VIDEO_WATERMARK,
            }
        }
        
        if reference_urls:
            payload["input"]["reference_urls"] = reference_urls
        
        response = requests.post(
            f"{config.VLLM_BASE_URL}/api/v1/services/aigc/video-generation/video-synthesis",
            headers=headers,
            json=payload,
            timeout=config.REQUEST_TIMEOUT,
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get("output") and result["output"].get("task_id"):
                return result["output"]["task_id"]
        
        if config.DEBUG:
            print(f"[Video Submit Error] {response.status_code}: {response.text}")
        return None
        
    except Exception as e:
        if config.DEBUG:
            print(f"[Video Submit Error] {e}")
        return None


def check_video_status(task_id: str) -> Dict[str, Any]:
    """
    Check video generation task status
    
    Args:
        task_id: Task ID
    
    Returns:
        Dictionary containing status, video_url, etc.
    """
    try:
        headers = {
            "Authorization": f"Bearer {config.VLLM_API_KEY}",
        }
        
        response = requests.get(
            f"{config.VLLM_BASE_URL}/api/v1/tasks/{task_id}",
            headers=headers,
            timeout=60,
        )
        
        if response.status_code == 200:
            result = response.json()
            output = result.get("output", {})
            
            return {
                "task_id": task_id,
                "status": output.get("task_status", "UNKNOWN"),
                "video_url": output.get("video_url"),
                "submit_time": output.get("submit_time"),
                "end_time": output.get("end_time"),
                "usage": result.get("usage", {}),
            }
        
        return {"task_id": task_id, "status": "FAILED", "error": response.text}
        
    except Exception as e:
        if config.DEBUG:
            print(f"[Video Check Error] {e}")
        return {"task_id": task_id, "status": "FAILED", "error": str(e)}


def generate_video(
    prompt: str,
    reference_urls: Optional[List[str]] = None,
    model: Optional[str] = None,
    size: Optional[str] = None,
    duration: Optional[int] = None,
    audio: Optional[bool] = None,
    output_dir: Optional[str] = None,
    wait_for_completion: bool = True,
) -> Optional[str]:
    """
    Generate video (synchronous wait for completion)
    
    Args:
        prompt: Video generation prompt
        reference_urls: List of reference resource URLs
        model: Model name
        size: Video size
        duration: Video duration
        audio: Whether to generate audio
        output_dir: Output directory
        wait_for_completion: Whether to wait for task completion
    
    Returns:
        Generated video local path, returns None on failure
    """
    # Submit task
    task_id = submit_video_generation(prompt, reference_urls, model, size, duration, audio)
    if not task_id:
        return None
    
    if not wait_for_completion:
        return task_id  # Return task ID for subsequent query
    
    # Poll until completion
    start_time = time.time()
    while time.time() - start_time < config.VIDEO_MAX_POLL_TIME:
        status_info = check_video_status(task_id)
        status = status_info.get("status")
        
        if status == "SUCCEEDED":
            video_url = status_info.get("video_url")
            if video_url:
                return download_video(video_url, output_dir)
            return None
        
        elif status in ["FAILED", "CANCELLED", "UNKNOWN"]:
            if config.DEBUG:
                print(f"[Video Generation Failed] Status: {status}")
            return None
        
        # Continue waiting
        time.sleep(config.VIDEO_POLL_INTERVAL)
    
    if config.DEBUG:
        print(f"[Video Generation Timeout]")
    return None


# ==================== Image Understanding VLLM ====================

def analyze_image(
    image_path: str,
    prompt: str = "Please describe the content of this image in detail.",
    model: Optional[str] = None,
) -> str:
    """
    Use VLLM to analyze image content
    
    Args:
        image_path: Image path
        prompt: Analysis prompt
        model: Model name
    
    Returns:
        Analysis result text
    """
    try:
        from dashscope import MultiModalConversation
        
        base64_img = encode_image_to_base64(image_path)
        if not base64_img:
            return ""
        
        messages = [{
            "role": "user",
            "content": [
                {"image": base64_img},
                {"text": prompt},
            ]
        }]
        
        response = MultiModalConversation.call(
            api_key=config.VLLM_API_KEY,
            model=model or config.VLLM_IMAGE_MODEL,
            messages=messages,
        )
        
        if response and response.output and response.output.choices:
            content = response.output.choices[0].message.content
            if isinstance(content, list):
                text_parts = [item.get('text', '') for item in content if isinstance(item, dict)]
                return ' '.join(text_parts)
            return str(content)
        
        return ""
        
    except Exception as e:
        if config.DEBUG:
            print(f"[Image Analysis Error] {e}")
        return ""
