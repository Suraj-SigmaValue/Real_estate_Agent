import json
import os
import time
from typing import Callable, Dict
from openai import OpenAI

from backend.tools.filters import filter_properties
from backend.agent.query_classifier import classify_query
from backend.agent.cache import tool_cache
from backend.agent.confidence import score_confidence

class AgentMetrics:
    def __init__(self):
        self.start_time = time.time()
        self.total_tokens = 0
        self.prompt_tokens = 0
        self.completion_tokens = 0
        self.tools_called = 0
        self.cache_hits = 0
        
    def add_tokens(self, usage):
        if hasattr(usage, 'total_tokens'):
            self.total_tokens += usage.total_tokens
            self.prompt_tokens += usage.prompt_tokens
            self.completion_tokens += usage.completion_tokens

    def finalize(self):
        duration = time.time() - self.start_time
        cost = (self.prompt_tokens / 1_000_000) * 5.0 + (self.completion_tokens / 1_000_000) * 15.0
        return {
            "duration_seconds": round(duration, 2),
            "total_tokens": self.total_tokens,
            "cost_usd": round(cost, 6),
            "tools_called": self.tools_called,
            "cache_hits": self.cache_hits
        }

SYSTEM_PROMPT = """You are a highly advanced Data Filtering Agent built for the Indian property market.

## CORE IDENTITY
You are a single-turn agent that receives a user query and calls the filter_properties tool to fetch data.

## INSTRUCTIONS
Extract ALL filtering criteria from the user's query and pass them to the tool simultaneously. Observe these strict definitions:
1. "cities": Broad metropolitan areas (e.g., Pune, Mumbai, Bangalore, Hyderabad, Thane).
2. "locations": Specific neighborhoods, suburbs, or micro-markets (e.g., Baner, Kiwale, Hinjewadi, Wakad, Koregaon Park).
3. "projects": Names of real estate buildings or developments (e.g., VTP Bellissimo, Om Paradise).
4. "property_types": Building types (e.g., flat, apartment, villa, commercial).

Examples to follow:
- User asks for "Baner and Kiwale of Pune for flat": Fill locations=["Baner", "Kiwale"], cities=["Pune"], property_types=["flat"].
- User asks for "Om Paradise's flat transaction": Fill projects=["Om Paradise"], property_types=["flat"].
- User asks for "give me amenity of bangalore and hyderabad": Fill cities=["Bangalore", "Hyderabad"].

DO NOT CALL MULTIPLE TOOLS. Call the filter_properties tool ONCE with all extracted arrays and instantly stop.
"""

class RealEstateAgent:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", "dummy"))
        self.metrics = AgentMetrics()
        
        self.functions: Dict[str, Callable] = {
            "filter_properties": filter_properties
        }

        self.tools = [
            {
                "type": "function", 
                "function": {
                    "name": "filter_properties", 
                    "description": "Filter the database by any combination of project, location, city, and property type. Use this single tool for ALL data queries.", 
                    "parameters": {
                        "type": "object", 
                        "properties": {
                            "projects": {"type": "array", "items": {"type": "string"}},
                            "locations": {"type": "array", "items": {"type": "string"}},
                            "cities": {"type": "array", "items": {"type": "string"}},
                            "property_types": {"type": "array", "items": {"type": "string"}}
                        }
                    }
                }
            }
        ]
        
    def execute_stream(self, question: str):
        """Generator yielding SSE events as the agent reasons and acts."""
        self.metrics = AgentMetrics()
        
        # Step 0: Classify the query
        parsed = classify_query(question)
        
        yield f"data: {json.dumps({'type': 'start', 'content': f'Filtering Data for query: {question}'})}\n\n"

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": parsed.enriched_prompt}
        ]
        
        is_done = False

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                tools=self.tools,
                tool_choice="auto"
            )
        except Exception as e:
            yield f"data: {json.dumps({'type': 'trace', 'content': f'❌ API Error: {str(e)}'})}\n\n"
            yield f"data: {json.dumps({'type': 'done', 'metrics': self.metrics.finalize()})}\n\n"
            return
        
        self.metrics.add_tokens(response.usage)
        msg = response.choices[0].message

        if getattr(msg, 'tool_calls', None):
            for tc in msg.tool_calls:
                fn_name = tc.function.name
                args = json.loads(tc.function.arguments)
                
                yield f"data: {json.dumps({'type': 'trace', 'content': f'▶ {fn_name}({json.dumps(args)})'})}\n\n"
                    
                if fn_name in self.functions:
                    try:
                        start_t = time.time()
                        result = self.functions[fn_name](**args)
                        duration = time.time() - start_t
                        self.metrics.tools_called += 1
                        
                        yield f"data: {json.dumps({'type': 'trace_update', 'content': f' → ✅ {duration:.2f}s'})}\n\n"
                        yield f"data: {json.dumps({'type': 'trace_finish', 'content': '✅ Preparing workflow tree and raw UI output...'})}\n\n"
                        
                        # Build the UI workflow string
                        tables_str = ", ".join(result.get("counts", {}).keys())
                        counts_str = ", ".join([f"{v} {k}" for k,v in result.get("counts", {}).items()])
                        
                        workflow_md = f"""### Execution Workflow
```mermaid
graph TD;
    UQ["User Query:<br> '{question}'"] --> Agent["LLM Intent Classifier"]
    Agent --> Tool["Tool Picked:<br>{fn_name}"]
    Tool --> Args["Arguments Extracted:<br>{json.dumps(args).replace('"', "'")}"]
    Args --> DBSources["Databases Queried:<br>{tables_str}"]
    DBSources --> FinalCounts["Filtered Results:<br>{counts_str}"]
```

### Raw Filtered Data
```json
{json.dumps(result["data"], indent=2, default=str)}
```
"""
                        
                        # Stream the workflow markup in larger chunks to prevent UI lag
                        lines = workflow_md.split('\n')
                        for line in lines:
                            yield f"data: {json.dumps({'type': 'report_chunk', 'content': line + '\n'})}\n\n"
                            
                    except Exception as e:
                        yield f"data: {json.dumps({'type': 'trace_update', 'content': f' → ❌ {str(e)}'})}\n\n"
                else:
                    yield f"data: {json.dumps({'type': 'trace_update', 'content': f' → ❌ Unknown Tool {fn_name}'})}\n\n"
                
                is_done = True
                break
                
        if not is_done:
            # Graceful fallback if model didn't call tool
            content = msg.content or "No filter tool was selected."
            yield f"data: {json.dumps({'type': 'trace_finish', 'content': '⚡ No specific tool selected...'})}\n\n"
            words = content.split(' ')
            for word in words:
                yield f"data: {json.dumps({'type': 'report_chunk', 'content': word + ' '})}\n\n"
                time.sleep(0.018)

        yield f"data: {json.dumps({'type': 'done', 'metrics': self.metrics.finalize()})}\n\n"
