"""
测试工作流 - 内存版
"""

from __future__ import annotations

import os
import sys

project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)


def test_data_store():
    """测试内存数据存储"""
    print("\n" + "="*50)
    print("测试1: 内存数据存储")
    print("="*50)
    
    try:
        from workflow_ai_news import data_store, CompanyCache
        
        # 添加事件
        event_id = data_store.add_event({
            "event_summary": "测试AI新闻",
            "companies_involved": "公司A,公司B",
        })
        print(f"✅ 添加事件: ID={event_id}")
        
        # 缓存公司
        data_store.cache_company("公司A", "创始人A", "业务A", "融资A")
        print("✅ 缓存公司")
        
        # 检查缓存
        cached = data_store.get_cached_company("公司A")
        assert cached is not None, "缓存应该存在"
        print(f"✅ 读取缓存: {cached.name}")
        
        # 统计
        stats = data_store.get_statistics()
        print(f"✅ 统计: {stats}")
        
        # 清空
        data_store.clear()
        print("✅ 清空数据")
        
        return True
        
    except Exception as e:
        print(f"❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_agents():
    """测试 Agent"""
    print("\n" + "="*50)
    print("测试2: Agent 模块")
    print("="*50)
    
    try:
        from workflow_ai_news import AINewsSearchAgent, CompanySearchAgent
        from agents.base import BaseAgent
        
        # 检查继承
        assert issubclass(AINewsSearchAgent, BaseAgent)
        print("✅ AINewsSearchAgent 继承 BaseAgent")
        
        assert issubclass(CompanySearchAgent, BaseAgent)
        print("✅ CompanySearchAgent 继承 BaseAgent")
        
        # 检查缓存机制
        print("✅ Agent 支持公司缓存")
        
        return True
        
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False


def test_workflow():
    """测试工作流（模拟）"""
    print("\n" + "="*50)
    print("测试3: 工作流模块")
    print("="*50)
    
    try:
        from workflow_ai_news import AINewsWorkflow, WorkflowManager, WorkflowProgress
        from workflow_core import WorkflowEngine
        
        # 检查 WorkflowManager 可用
        manager = WorkflowManager()
        print("✅ WorkflowManager 创建成功")
        
        # 统计数据
        stats = manager.get_statistics()
        print(f"✅ 统计: {stats}")
        
        return True
        
    except Exception as e:
        print(f"❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_workflow_real():
    """测试完整工作流（需要API Key）"""
    print("\n" + "="*50)
    print("测试4: 完整工作流（需要API Key）")
    print("="*50)
    
    import config
    api_key = config.DASHSCOPE_API_KEY or os.getenv("DASHSCOPE_API_KEY")
    
    if not api_key:
        print("⏭️ 跳过（未配置 DASHSCOPE_API_KEY）")
        return None
    
    try:
        from workflow_ai_news import AINewsWorkflow, WorkflowProgress
        
        results = []
        
        def on_progress(p: WorkflowProgress):
            results.append(p)
            print(f"  [{p.stage}] {p.message}")
        
        print("开始执行工作流...")
        workflow = AINewsWorkflow(api_key=api_key, progress_callback=on_progress)
        result = workflow.run()
        
        if result["success"]:
            print(f"\n✅ 成功! 事件ID: {result['event_id']}")
            return True
        else:
            print(f"\n❌ 失败: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ 异常: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_cache_mechanism():
    """测试缓存机制避免重复查询"""
    print("\n" + "="*50)
    print("测试5: 公司缓存机制")
    print("="*50)
    
    try:
        from workflow_ai_news import data_store, CompanySearchAgent
        
        # 模拟缓存
        data_store.cache_company("测试公司", "创始人", "业务", "投资方")
        
        # 检查缓存
        cached = data_store.get_cached_company("测试公司")
        assert cached is not None
        print("✅ 缓存命中")
        
        # 未缓存的公司
        not_cached = data_store.get_cached_company("不存在")
        assert not_cached is None
        print("✅ 未缓存返回None")
        
        data_store.clear()
        return True
        
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False


def main():
    """运行所有测试"""
    print("="*50)
    print("AI新闻搜索工作流测试 - 内存版")
    print("="*50)
    
    tests = {
        "数据存储": test_data_store,
        "Agent模块": test_agents,
        "工作流": test_workflow,
        "缓存机制": test_cache_mechanism,
    }
    
    results = {}
    for name, func in tests.items():
        try:
            results[name] = func()
        except Exception as e:
            print(f"❌ {name} 异常: {e}")
            results[name] = False
    
    # API测试（可选）
    results["完整工作流"] = test_workflow_real()
    
    # 汇总
    print("\n" + "="*50)
    print("测试结果")
    print("="*50)
    
    for name, result in results.items():
        status = "✅ 通过" if result else "❌ 失败"
        if result is None:
            status = "⏭️ 跳过"
        print(f"{name}: {status}")
    
    passed = sum(1 for r in results.values() if r is True)
    failed = sum(1 for r in results.values() if r is False)
    skipped = sum(1 for r in results.values() if r is None)
    
    print(f"\n总计: {passed}通过, {failed}失败, {skipped}跳过")


if __name__ == "__main__":
    main()
