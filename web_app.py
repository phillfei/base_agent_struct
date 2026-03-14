"""
Web可视化界面 - 支持用户自定义 API Key
"""

from __future__ import annotations

import os
import sys
from typing import Dict, Any, Optional

from flask import Flask, render_template_string, jsonify, request, session
from flask_cors import CORS

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import config
from workflow_ai_news import (
    AINewsWorkflow, WorkflowManager, WorkflowProgress,
    data_store
)

app = Flask(__name__)
app.secret_key = "ai-news-search-secret-key-change-in-production"  # 用于 session
CORS(app)

# 全局工作流锁
workflow_lock = False


# ==================== HTML 模板 ====================

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI新闻搜索</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: #f5f5f5;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            padding: 20px;
        }
        h1 {
            text-align: center;
            color: #333;
            margin-bottom: 20px;
        }
        .api-status {
            padding: 10px 15px;
            border-radius: 4px;
            margin-bottom: 15px;
            font-size: 14px;
        }
        .api-status.ok {
            background: #f6ffed;
            border: 1px solid #b7eb8f;
            color: #52c41a;
        }
        .api-status.error {
            background: #fff2f0;
            border: 1px solid #ffccc7;
            color: #ff4d4f;
        }
        .stats {
            display: flex;
            gap: 12px;
            margin-bottom: 20px;
        }
        .stat-card {
            background: #1890ff;
            color: white;
            padding: 12px 20px;
            border-radius: 6px;
            flex: 1;
            text-align: center;
        }
        .stat-number {
            font-size: 24px;
            font-weight: bold;
        }
        .stat-label {
            font-size: 12px;
        }
        .controls {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }
        button {
            background: #1890ff;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
        }
        button:hover {
            background: #40a9ff;
        }
        button:disabled {
            background: #ccc;
            cursor: not-allowed;
        }
        button.secondary {
            background: #f0f0f0;
            color: #333;
        }
        button.secondary:hover {
            background: #e0e0e0;
        }
        button.danger {
            background: #ff4d4f;
        }
        button.danger:hover {
            background: #ff7875;
        }
        button.success {
            background: #52c41a;
        }
        button.success:hover {
            background: #73d13d;
        }
        .status {
            padding: 10px;
            background: #f6ffed;
            border: 1px solid #b7eb8f;
            border-radius: 4px;
            margin-bottom: 20px;
            display: none;
        }
        .status.active {
            display: block;
        }
        .status.error {
            background: #fff2f0;
            border-color: #ffccc7;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
        }
        th, td {
            padding: 10px;
            text-align: left;
            border-bottom: 1px solid #eee;
        }
        th {
            background: #fafafa;
            font-weight: 600;
        }
        .company-tag {
            display: inline-block;
            background: #e6f7ff;
            color: #1890ff;
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 11px;
            margin: 2px;
        }
        .company-info {
            font-size: 11px;
            color: #666;
            margin-top: 2px;
        }
        .empty {
            text-align: center;
            padding: 40px;
            color: #999;
        }
        /* Modal */
        .modal {
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.5);
        }
        .modal.active {
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .modal-content {
            background: white;
            padding: 30px;
            border-radius: 8px;
            width: 90%;
            max-width: 500px;
        }
        .modal-title {
            font-size: 18px;
            margin-bottom: 20px;
            font-weight: 600;
        }
        .form-group {
            margin-bottom: 15px;
        }
        .form-group label {
            display: block;
            margin-bottom: 5px;
            font-size: 14px;
            color: #666;
        }
        .form-group input, .form-group select {
            width: 100%;
            padding: 10px;
            border: 1px solid #d9d9d9;
            border-radius: 4px;
            font-size: 14px;
        }
        .form-group input:focus {
            outline: none;
            border-color: #1890ff;
        }
        .form-hint {
            font-size: 12px;
            color: #999;
            margin-top: 5px;
        }
        .modal-buttons {
            display: flex;
            gap: 10px;
            justify-content: flex-end;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 AI新闻搜索系统</h1>
        
        <div class="api-status" id="apiStatus">
            <span id="apiStatusText">检查 API Key 中...</span>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-number" id="statEvents">0</div>
                <div class="stat-label">新闻事件</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="statCached">0</div>
                <div class="stat-label">缓存公司</div>
            </div>
        </div>
        
        <div class="controls">
            <button id="btnStart" onclick="startSearch()">开始新搜索</button>
            <button onclick="loadData()">刷新表格</button>
            <button class="secondary" onclick="showApiModal()">⚙️ 设置 API Key</button>
            <button class="success" onclick="exportData()">导出CSV</button>
            <button class="danger" onclick="clearData()">清空数据</button>
        </div>
        
        <div class="status" id="status"></div>
        
        <table>
            <thead>
                <tr>
                    <th width="40">ID</th>
                    <th width="35%">活动总结</th>
                    <th>参与公司</th>
                    <th width="80">时间</th>
                </tr>
            </thead>
            <tbody id="tableBody">
                <tr><td colspan="4" class="empty">点击"开始新搜索"开始</td></tr>
            </tbody>
        </table>
    </div>
    
    <!-- API Key 设置弹窗 -->
    <div class="modal" id="apiModal">
        <div class="modal-content">
            <div class="modal-title">设置 API Key</div>
            
            <div class="form-group">
                <label>DashScope API Key</label>
                <input type="password" id="apiKeyInput" placeholder="sk-...">
                <div class="form-hint">从 <a href="https://bailian.console.aliyun.com" target="_blank">阿里云百炼控制台</a> 获取</div>
            </div>
            
            <div class="form-group">
                <label>选择模型</label>
                <select id="modelSelect">
                    <option value="qwen-plus">qwen-plus（推荐，性价比高）</option>
                    <option value="qwen-max">qwen-max（更强但更贵）</option>
                    <option value="qwen-turbo">qwen-turbo（最快，便宜）</option>
                </select>
            </div>
            
            <div class="modal-buttons">
                <button class="secondary" onclick="hideApiModal()">取消</button>
                <button onclick="saveApiKey()">保存</button>
            </div>
        </div>
    </div>

    <script>
        let currentModel = 'qwen-plus';
        
        // 检查 API Key 状态
        async function checkApiStatus() {
            try {
                const res = await fetch('/api/status');
                const data = await res.json();
                
                const statusDiv = document.getElementById('apiStatus');
                const statusText = document.getElementById('apiStatusText');
                
                if (data.has_api_key) {
                    statusDiv.className = 'api-status ok';
                    statusText.textContent = `✅ API Key 已设置 (${data.model})`;
                    currentModel = data.model;
                } else {
                    statusDiv.className = 'api-status error';
                    statusText.textContent = '⚠️ 请先点击"设置 API Key"配置你的阿里云 API Key';
                }
            } catch (e) {
                console.error('检查状态失败:', e);
            }
        }
        
        // 加载数据
        async function loadData() {
            try {
                const res = await fetch('/api/events');
                const data = await res.json();
                
                if (data.success) {
                    renderTable(data.data);
                    document.getElementById('statEvents').textContent = data.stats.total_events;
                    document.getElementById('statCached').textContent = data.stats.cached_companies;
                }
            } catch (e) {
                console.error('加载失败:', e);
            }
        }
        
        // 渲染表格
        function renderTable(events) {
            const tbody = document.getElementById('tableBody');
            
            if (events.length === 0) {
                tbody.innerHTML = '<tr><td colspan="4" class="empty">暂无数据</td></tr>';
                return;
            }
            
            tbody.innerHTML = events.map(event => {
                const companies = event.companies || [];
                const companiesHtml = companies.map(c => `
                    <div style="margin:3px 0;">
                        <span class="company-tag">${c.name}</span>
                        ${c.founder ? `<div class="company-info">${c.founder} | ${c.business} | ${c.investors}</div>` : ''}
                    </div>
                `).join('');
                
                return `
                    <tr>
                        <td>${event.id}</td>
                        <td>${event.event_summary}</td>
                        <td>${companiesHtml}</td>
                        <td>${event.created_at}</td>
                    </tr>
                `;
            }).join('');
        }
        
        // 显示状态
        function showStatus(msg, type='info') {
            const status = document.getElementById('status');
            status.textContent = msg;
            status.className = 'status active' + (type === 'error' ? ' error' : '');
        }
        
        function hideStatus() {
            document.getElementById('status').className = 'status';
        }
        
        // 显示/隐藏 API Key 弹窗
        function showApiModal() {
            document.getElementById('apiModal').classList.add('active');
        }
        
        function hideApiModal() {
            document.getElementById('apiModal').classList.remove('active');
        }
        
        // 保存 API Key
        async function saveApiKey() {
            const apiKey = document.getElementById('apiKeyInput').value.trim();
            const model = document.getElementById('modelSelect').value;
            
            if (!apiKey) {
                alert('请输入 API Key');
                return;
            }
            
            if (!apiKey.startsWith('sk-')) {
                alert('API Key 格式不正确，应以 sk- 开头');
                return;
            }
            
            try {
                const res = await fetch('/api/set-key', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({api_key: apiKey, model: model})
                });
                
                const data = await res.json();
                
                if (data.success) {
                    hideApiModal();
                    checkApiStatus();
                    showStatus('API Key 设置成功！');
                    setTimeout(hideStatus, 3000);
                } else {
                    alert(data.error || '设置失败');
                }
            } catch (e) {
                alert('网络错误');
            }
        }
        
        // 开始搜索
        async function startSearch() {
            const btn = document.getElementById('btnStart');
            btn.disabled = true;
            showStatus('搜索进行中，请耐心等待（约1-2分钟）...');
            
            try {
                const res = await fetch('/api/workflow/run', {method: 'POST'});
                const data = await res.json();
                
                if (data.success) {
                    showStatus('搜索完成！');
                    loadData();
                } else {
                    showStatus(data.error || '搜索失败', 'error');
                }
            } catch (e) {
                showStatus('网络错误', 'error');
            } finally {
                btn.disabled = false;
                setTimeout(hideStatus, 3000);
            }
        }
        
        // 清空数据
        async function clearData() {
            if (!confirm('确定清空所有数据？')) return;
            
            try {
                await fetch('/api/clear', {method: 'POST'});
                loadData();
            } catch (e) {
                alert('清空失败');
            }
        }
        
        // 导出数据
        function exportData() {
            window.location.href = '/api/export';
        }
        
        // 初始化
        checkApiStatus();
        loadData();
    </script>
</body>
</html>
"""


# ==================== API 路由 ====================

@app.route("/")
def index():
    """主页"""
    return render_template_string(HTML_TEMPLATE)


@app.route("/api/status")
def api_status():
    """获取 API Key 状态"""
    return jsonify({
        "success": True,
        "has_api_key": bool(session.get("api_key")),
        "model": session.get("model", "qwen-plus"),
    })


@app.route("/api/set-key", methods=["POST"])
def set_api_key():
    """设置 API Key"""
    data = request.json or {}
    api_key = data.get("api_key", "").strip()
    model = data.get("model", "qwen-plus")
    
    if not api_key:
        return jsonify({"success": False, "error": "API Key 不能为空"}), 400
    
    if not api_key.startswith("sk-"):
        return jsonify({"success": False, "error": "API Key 格式不正确"}), 400
    
    # 保存到 session
    session["api_key"] = api_key
    session["model"] = model
    
    return jsonify({"success": True})


@app.route("/api/events")
def api_events():
    """获取所有事件"""
    return jsonify({
        "success": True,
        "data": data_store.get_all_events(),
        "stats": data_store.get_statistics(),
    })


@app.route("/api/clear", methods=["POST"])
def api_clear():
    """清空数据"""
    data_store.clear()
    return jsonify({"success": True})


@app.route("/api/export")
def api_export():
    """导出所有数据到 CSV"""
    filepath = data_store.export_to_csv("all_events.csv")
    if filepath and os.path.exists(filepath):
        from flask import send_file
        return send_file(filepath, as_attachment=True, download_name="ai_news_export.csv")
    return jsonify({"success": False, "error": "导出失败"}), 500


@app.route("/api/workflow/run", methods=["POST"])
def api_workflow_run():
    """执行工作流"""
    global workflow_lock
    
    # 检查 API Key
    api_key = session.get("api_key")
    model = session.get("model", "qwen-plus")
    
    if not api_key:
        return jsonify({"success": False, "error": "请先设置 API Key"}), 401
    
    if workflow_lock:
        return jsonify({"success": False, "error": "已有搜索任务进行中，请稍后再试"}), 429
    
    workflow_lock = True
    
    try:
        manager = WorkflowManager()
        result = manager.run_new_workflow(api_key=api_key, model=model)
        
        if result["success"]:
            return jsonify({"success": True, "event_id": result["event_id"]})
        else:
            return jsonify({"success": False, "error": result.get("error")}), 500
            
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        workflow_lock = False


# ==================== 启动 ====================

def run_server(host: str = "0.0.0.0", port: int = 5000, debug: bool = False):
    """Start server (using waitress WSGI server)"""
    from waitress import serve
    
    # Parse arguments when called from command line (entry point)
    import sys
    if len(sys.argv) > 1:
        import argparse
        parser = argparse.ArgumentParser()
        parser.add_argument("--host", default="0.0.0.0")
        parser.add_argument("--port", type=int, default=5000)
        args = parser.parse_args()
        host = args.host
        port = args.port
    
    print("="*50)
    print("🚀 AI News Search System")
    print("="*50)
    print(f"Access: http://{host if host != '0.0.0.0' else 'localhost'}:{port}")
    print("="*50)
    
    serve(app, host=host, port=port, threads=10)


if __name__ == "__main__":
    run_server()
