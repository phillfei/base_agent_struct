"""
AI News Search Workflow - CSV Version (No Database)
Data saved as CSV files for easy viewing and backup
"""

from __future__ import annotations

import os
import sys
import json
import time
import csv
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from pydantic import BaseModel, Field

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import config
from workflow_core import WorkflowEngine
from agents.base import AgentConfig
from agents.base import BaseAgent


# ==================== Data Directory ====================

DATA_DIR = os.path.join(project_root, "data")
os.makedirs(DATA_DIR, exist_ok=True)

EVENTS_CSV = os.path.join(DATA_DIR, "events.csv")
COMPANIES_CSV = os.path.join(DATA_DIR, "companies_cache.csv")


# ==================== In-Memory Data Store (with CSV Persistence) ====================

@dataclass
class CompanyCache:
    """Company information cache"""
    name: str
    founder: str = ""
    business: str = ""
    investors: str = ""
    cached_at: float = field(default_factory=time.time)


class DataStore:
    """In-memory data store + CSV persistence"""
    
    def __init__(self):
        self.events: List[Dict[str, Any]] = []
        self.companies_cache: Dict[str, CompanyCache] = {}
        self._next_event_id = 1
        
        # Load from CSV on startup
        self._load_from_csv()
    
    def add_event(self, event_data: Dict[str, Any]) -> int:
        """Add event, return event ID"""
        event_id = self._next_event_id
        self._next_event_id += 1
        
        event_data["id"] = event_id
        event_data["created_at"] = time.strftime("%Y-%m-%d %H:%M")
        self.events.append(event_data)
        
        # Save to CSV immediately
        self._save_events_to_csv()
        
        return event_id
    
    def update_event(self, event_id: int, updates: Dict[str, Any]):
        """Update event"""
        for event in self.events:
            if event.get("id") == event_id:
                event.update(updates)
                break
        # Save to CSV
        self._save_events_to_csv()
    
    def get_cached_company(self, name: str) -> Optional[CompanyCache]:
        """Get cached company info"""
        return self.companies_cache.get(name)
    
    def cache_company(self, name: str, founder: str, business: str, investors: str):
        """Cache company info"""
        self.companies_cache[name] = CompanyCache(
            name=name,
            founder=founder,
            business=business,
            investors=investors,
        )
        # Save to CSV
        self._save_companies_to_csv()
    
    def get_all_events(self) -> List[Dict[str, Any]]:
        """Get all events"""
        return sorted(self.events, key=lambda x: x.get("id", 0), reverse=True)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return {
            "total_events": len(self.events),
            "cached_companies": len(self.companies_cache),
        }
    
    def clear(self):
        """Clear all data"""
        self.events.clear()
        self.companies_cache.clear()
        self._next_event_id = 1
        # Clear CSV files
        self._save_events_to_csv()
        self._save_companies_to_csv()
    
    # ==================== CSV Operations ====================
    
    def _load_from_csv(self):
        """Load data from CSV"""
        # Load events
        if os.path.exists(EVENTS_CSV):
            try:
                with open(EVENTS_CSV, 'r', encoding='utf-8', newline='') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        event = {
                            "id": int(row["id"]),
                            "event_summary": row["event_summary"],
                            "companies_involved": row["companies_involved"],
                            "created_at": row["created_at"],
                            "companies": json.loads(row.get("companies", "[]")),
                        }
                        self.events.append(event)
                        # Update next_id
                        if event["id"] >= self._next_event_id:
                            self._next_event_id = event["id"] + 1
                print(f"[DataStore] Loaded {len(self.events)} events from CSV")
            except Exception as e:
                print(f"[DataStore] Failed to load events.csv: {e}")
        
        # Load company cache
        if os.path.exists(COMPANIES_CSV):
            try:
                with open(COMPANIES_CSV, 'r', encoding='utf-8', newline='') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        cache = CompanyCache(
                            name=row["name"],
                            founder=row["founder"],
                            business=row["business"],
                            investors=row["investors"],
                            cached_at=float(row.get("cached_at", 0)),
                        )
                        self.companies_cache[row["name"]] = cache
                print(f"[DataStore] Loaded {len(self.companies_cache)} company caches from CSV")
            except Exception as e:
                print(f"[DataStore] Failed to load companies.csv: {e}")
    
    def _save_events_to_csv(self):
        """Save events to CSV"""
        try:
            with open(EVENTS_CSV, 'w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                # Write header
                writer.writerow(["id", "event_summary", "companies_involved", "created_at", "companies"])
                # Write data
                for event in self.events:
                    writer.writerow([
                        event["id"],
                        event["event_summary"],
                        event.get("companies_involved", ""),
                        event.get("created_at", ""),
                        json.dumps(event.get("companies", []), ensure_ascii=False),
                    ])
        except Exception as e:
            print(f"[DataStore] Failed to save events.csv: {e}")
    
    def _save_companies_to_csv(self):
        """Save company cache to CSV"""
        try:
            with open(COMPANIES_CSV, 'w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                # Write header
                writer.writerow(["name", "founder", "business", "investors", "cached_at"])
                # Write data
                for name, cache in self.companies_cache.items():
                    writer.writerow([
                        cache.name,
                        cache.founder,
                        cache.business,
                        cache.investors,
                        cache.cached_at,
                    ])
        except Exception as e:
            print(f"[DataStore] Failed to save companies.csv: {e}")
    
    def export_to_csv(self, filename: str = "export.csv") -> str:
        """Export all data to a single CSV (for user download)"""
        filepath = os.path.join(DATA_DIR, filename)
        try:
            with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:  # utf-8-sig for Excel
                writer = csv.writer(f)
                # Write header
                writer.writerow([
                    "EventID", "Summary", "CompanyName", "Founder", 
                    "Business", "Investors", "SearchTime"
                ])
                # Write data
                for event in self.events:
                    companies = event.get("companies", [])
                    if companies:
                        for company in companies:
                            writer.writerow([
                                event["id"],
                                event["event_summary"],
                                company.get("name", ""),
                                company.get("founder", ""),
                                company.get("business", ""),
                                company.get("investors", ""),
                                event.get("created_at", ""),
                            ])
                    else:
                        # Event with no company info
                        writer.writerow([
                            event["id"],
                            event["event_summary"],
                            "",
                            "",
                            "",
                            "",
                            event.get("created_at", ""),
                        ])
            print(f"[DataStore] Exported to: {filepath}")
            return filepath
        except Exception as e:
            print(f"[DataStore] Export failed: {e}")
            return ""


# Global data store instance
data_store = DataStore()


# ==================== Output Models ====================

class AINewsSearchOutput(BaseModel):
    """AI news search output"""
    event_summary: str = Field(description="Event summary")
    companies: List[str] = Field(default_factory=list, description="List of companies involved")


class CompanySearchOutput(BaseModel):
    """Company search output"""
    company_name: str = Field(description="Company name")
    founder_background: str = Field(description="Founder background")
    company_business: str = Field(description="Company business")
    investors: str = Field(description="Investors")


# ==================== Agent Definitions ====================

class AINewsSearchAgent(BaseAgent[AINewsSearchOutput]):
    """AI news search agent"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "qwen-plus"):
        self.api_key = api_key
        self.model = model
        super().__init__(AgentConfig(
            name="AINewsSearchAgent",
            role="AI News Researcher",
            goal="Search AI tech news",
            temperature=0.7,
            use_json_mode=True,
            json_schema=AINewsSearchOutput,
        ))
    
    def run(self, **kwargs) -> AINewsSearchOutput:
        """Search AI news"""
        try:
            import dashscope
            dashscope.api_key = self.api_key
            
            prompt = """Search for AI tech news in the last 7 days, return JSON:
{"event_summary": "Event summary (within 50 chars)", "companies": ["Company1", "Company2"]}"""
            
            response = dashscope.Generation.call(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                enable_search=True,
                search_options={"freshness": 7},
                result_format="message",
                response_format={"type": "json_object"},
            )
            
            if response.status_code == 200:
                data = json.loads(response.output.choices[0].message.content)
                return AINewsSearchOutput(
                    event_summary=data.get("event_summary", "")[:80],
                    companies=data.get("companies", [])[:10],
                )
        except Exception as e:
            print(f"News search failed: {e}")
        
        return AINewsSearchOutput(event_summary="", companies=[])


class CompanySearchAgent(BaseAgent[CompanySearchOutput]):
    """Company info search agent with cache"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "qwen-plus"):
        self.api_key = api_key
        self.model = model
        super().__init__(AgentConfig(
            name="CompanySearchAgent",
            role="Company Researcher",
            goal="Search company information",
            temperature=0.7,
            use_json_mode=True,
            json_schema=CompanySearchOutput,
        ))
    
    def run(self, company_name: str = "", **kwargs) -> CompanySearchOutput:
        """Search company info (with cache check)"""
        
        # 1. Check cache
        cached = data_store.get_cached_company(company_name)
        if cached:
            print(f"  📦 Using cache: {company_name}")
            return CompanySearchOutput(
                company_name=cached.name,
                founder_background=cached.founder[:50],
                company_business=cached.business[:50],
                investors=cached.investors[:50],
            )
        
        # 2. Call API to search
        try:
            import dashscope
            dashscope.api_key = self.api_key
            
            prompt = f"""Search for company "{company_name}" info, return JSON:
{{"company_name": "Company Name", "founder_background": "Founder (30 chars)", "company_business": "Business (30 chars)", "investors": "Investors (30 chars)"}}"""
            
            response = dashscope.Generation.call(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                enable_search=True,
                search_options={"enable_search_extension": True},
                result_format="message",
                response_format={"type": "json_object"},
            )
            
            if response.status_code == 200:
                data = json.loads(response.output.choices[0].message.content)
                result = CompanySearchOutput(
                    company_name=data.get("company_name", company_name)[:30],
                    founder_background=(data.get("founder_background") or "N/A")[:50],
                    company_business=(data.get("company_business") or "N/A")[:50],
                    investors=(data.get("investors") or "N/A")[:50],
                )
                
                # 3. Cache result
                data_store.cache_company(
                    name=company_name,
                    founder=result.founder_background,
                    business=result.company_business,
                    investors=result.investors,
                )
                return result
                
        except Exception as e:
            print(f"Company search failed: {e}")
        
        return CompanySearchOutput(
            company_name=company_name,
            founder_background="N/A",
            company_business="N/A",
            investors="N/A",
        )


# ==================== Workflow ====================

@dataclass
class WorkflowProgress:
    """Workflow progress"""
    stage: str = ""
    message: str = ""
    event_id: Optional[int] = None
    company_name: str = ""
    company_info: Optional[Dict] = None
    total_companies: int = 0
    current_company_index: int = 0
    event_summary: str = ""
    companies_list: List[str] = field(default_factory=list)


class AINewsWorkflow(WorkflowEngine):
    """AI news search workflow - CSV save version"""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "qwen-plus",
        progress_callback: Optional[Callable[[WorkflowProgress], None]] = None,
    ):
        super().__init__(name="AINewsWorkflow")
        self.api_key = api_key or config.DASHSCOPE_API_KEY or os.getenv("DASHSCOPE_API_KEY")
        self.model = model or config.DASHSCOPE_MODEL or "qwen-plus"
        self.progress_callback = progress_callback
        
        if not self.api_key:
            raise ValueError("Please provide DashScope API Key")
    
    def run(self) -> Dict[str, Any]:
        """Execute workflow"""
        result = {"success": False, "event_id": None, "error": None}
        
        try:
            # ===== Step 1: Search news =====
            self._notify(WorkflowProgress(
                stage="searching_news",
                message="Searching AI news..."
            ))
            
            news_agent = AINewsSearchAgent(self.api_key, self.model)
            news = news_agent.run()
            
            if not news.event_summary:
                raise ValueError("No news found")
            
            # Create event (save to memory + CSV)
            event_data = {
                "event_summary": news.event_summary,
                "companies_involved": ",".join(news.companies),
                "companies": [],
            }
            event_id = data_store.add_event(event_data)
            result["event_id"] = event_id
            
            # Notify
            self._notify(WorkflowProgress(
                stage="news_found",
                event_id=event_id,
                event_summary=news.event_summary,
                companies_list=news.companies,
                total_companies=len(news.companies),
                message=f"Found news, {len(news.companies)} companies involved"
            ))
            
            # ===== Step 2: Search companies (with cache) =====
            company_agent = CompanySearchAgent(self.api_key, self.model)
            company_results = []
            
            for i, company_name in enumerate(news.companies, 1):
                self._notify(WorkflowProgress(
                    stage="searching_company",
                    event_id=event_id,
                    company_name=company_name,
                    current_company_index=i,
                    total_companies=len(news.companies),
                    message=f"[{i}/{len(news.companies)}] Searching: {company_name}"
                ))
                
                # Search
                company_info = company_agent.run(company_name=company_name)
                company_results.append(company_info)
                
                # Update event data (auto save to CSV)
                company_data = {
                    "name": company_info.company_name,
                    "founder": company_info.founder_background,
                    "business": company_info.company_business,
                    "investors": company_info.investors,
                }
                event_data["companies"].append(company_data)
                data_store.update_event(event_id, {"companies": event_data["companies"]})
                
                # Notify
                self._notify(WorkflowProgress(
                    stage="company_updated",
                    event_id=event_id,
                    company_name=company_name,
                    company_info=company_data,
                    current_company_index=i,
                    total_companies=len(news.companies),
                    event_summary=news.event_summary,
                    companies_list=news.companies,
                    message=f"[{i}/{len(news.companies)}] Done: {company_name}"
                ))
                
                # Delay
                if i < len(news.companies):
                    time.sleep(0.5)
            
            # Done, export CSV
            export_path = data_store.export_to_csv(f"export_{event_id}.csv")
            
            result["success"] = True
            result["export_path"] = export_path
            
            self._notify(WorkflowProgress(
                stage="completed",
                event_id=event_id,
                event_summary=news.event_summary,
                companies_list=news.companies,
                message="Search completed, data saved"
            ))
            
        except Exception as e:
            result["error"] = str(e)
            self._notify(WorkflowProgress(
                stage="error",
                message=f"Error: {e}"
            ))
        
        return result
    
    def _notify(self, progress: WorkflowProgress):
        """Send progress notification"""
        if self.progress_callback:
            try:
                self.progress_callback(progress)
            except Exception as e:
                print(f"Progress callback error: {e}")


class WorkflowManager:
    """Workflow manager"""
    
    def run_new_workflow(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        progress_callback: Optional[Callable[[WorkflowProgress], None]] = None,
    ) -> Dict[str, Any]:
        """Run new workflow"""
        workflow = AINewsWorkflow(
            api_key=api_key,
            model=model,
            progress_callback=progress_callback,
        )
        return workflow.run()
    
    def get_all_events(self) -> List[Dict[str, Any]]:
        """Get all events"""
        return data_store.get_all_events()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return data_store.get_statistics()
    
    def clear_data(self):
        """Clear all data"""
        data_store.clear()
    
    def export_all_data(self, filename: str = "all_data.csv") -> str:
        """Export all data to CSV"""
        return data_store.export_to_csv(filename)


# Global manager instance
workflow_manager = WorkflowManager()


# ==================== CLI Entry Point ====================

def main():
    """Command line entry"""
    import argparse
    
    parser = argparse.ArgumentParser(description="AI News Search - CSV Version")
    parser.add_argument("--api-key", help="DashScope API Key")
    parser.add_argument("--model", default="qwen-plus", help="Model")
    parser.add_argument("--clear", action="store_true", help="Clear data")
    parser.add_argument("--export", help="Export CSV filename")
    parser.add_argument("--list", action="store_true", help="List all events")
    
    args = parser.parse_args()
    
    if args.clear:
        data_store.clear()
        print("✅ Data cleared")
        return
    
    if args.export:
        path = data_store.export_to_csv(args.export)
        if path:
            print(f"✅ Exported to: {path}")
        return
    
    if args.list:
        events = data_store.get_all_events()
        print(f"\nTotal {len(events)} events:\n")
        for event in events:
            print(f"[{event['id']}] {event['event_summary']}")
            print(f"   Companies: {event.get('companies_involved', 'None')}")
            print(f"   Time: {event.get('created_at')}\n")
        return
    
    # Run workflow
    api_key = args.api_key or config.DASHSCOPE_API_KEY or os.getenv("DASHSCOPE_API_KEY")
    
    # If no API key, prompt interactively
    if not api_key:
        print("\nPlease enter your DashScope API Key")
        print("Get from: https://bailian.console.aliyun.com")
        print("-" * 50)
        api_key = input("API Key: ").strip()
        
        if not api_key:
            print("❌ API Key cannot be empty")
            return
        
        if not api_key.startswith("sk-"):
            print("❌ API Key format incorrect, should start with sk-")
            return
        
        # Select model
        print("\nSelect model:")
        print("1. qwen-plus (recommended, good value)")
        print("2. qwen-max (stronger but more expensive)")
        print("3. qwen-turbo (fastest, cheap)")
        model_choice = input("Select (1-3, default 1): ").strip() or "1"
        
        model_map = {"1": "qwen-plus", "2": "qwen-max", "3": "qwen-turbo"}
        args.model = model_map.get(model_choice, "qwen-plus")
    
    def on_progress(p: WorkflowProgress):
        print(f"[{p.stage}] {p.message}")
    
    print("="*50)
    print("AI News Search - CSV Version")
    print(f"Data directory: {DATA_DIR}")
    print(f"Model: {args.model}")
    print("="*50)
    
    result = workflow_manager.run_new_workflow(
        api_key=api_key,
        model=args.model,
        progress_callback=on_progress,
    )
    
    if result["success"]:
        print(f"\n✅ Done! Event ID: {result['event_id']}")
        if result.get("export_path"):
            print(f"📄 Export file: {result['export_path']}")
    else:
        print(f"\n❌ Failed: {result.get('error')}")


if __name__ == "__main__":
    main()
