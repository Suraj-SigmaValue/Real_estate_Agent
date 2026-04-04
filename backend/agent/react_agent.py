import json
import os
import time
from typing import Callable, Dict
from openai import OpenAI
from sqlalchemy import text

from backend.tools.filters import filter_properties
from backend.database.db import engine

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


SOURCE_PICKER_PROMPT_TEMPLATE = """You are an Intelligent Source Picker for a real-estate assistant.
Decide whether a user's query should be answered from INTERNAL_DATA or EXTERNAL_WEB.

Return strict JSON only:
{{
  "source":"INTERNAL_DATA|EXTERNAL_WEB",
  "reason":"short reason",
  "preferred_dbs":["transactions|projects|listings|amenities"]
}}

Use the following INTERNAL schema map from DB definitions:

{schema_info}

Routing rules:
1) Choose INTERNAL_DATA only if user intent can be answered from these DB attributes.
2) Choose EXTERNAL_WEB for requests that need fresh web info, policy/news, or facts not represented by schema.
3) If query mixes both, prefer INTERNAL_DATA if a meaningful internal answer is possible.
4) When source is INTERNAL_DATA, pick preferred_dbs (one or more) that best match intent.
5) CRITICAL: In the "reason" field, you MUST explain exactly which user words matched which specific DB column names and their meanings. e.g. "Matched 'rate' → transactions.price_per_sq_ft (The price of the unit)". ensure you consider "transactions" DB for any rate/price/cost/value inquiries.
"""

FILTERING_TOOL_PROMPT = """You are a highly advanced Data Filtering Agent built for the Indian property market.

## CORE IDENTITY
You are a single-turn agent that receives a user query and calls the filter_properties tool to fetch data.

## INSTRUCTIONS
Extract ALL filtering criteria from the user's query and pass them to the tool simultaneously. Observe these strict definitions:
1. "cities": Broad metropolitan areas (e.g., Pune, Mumbai, Bangalore, Hyderabad, Thane). ALWAYS normalize legacy city names to their modern equivalents before querying (e.g. normalize 'Bombay' to 'Mumbai', 'Poona' to 'Pune', 'Madras' to 'Chennai'). The database only contains modern names.
2. "locations": Specific neighborhoods, suburbs, or micro-markets (e.g., Baner, Kiwale, Hinjewadi, Wakad, Koregaon Park).
3. "projects": Names of real estate buildings or developments (e.g., VTP Bellissimo, Om Paradise).
4. "property_types": Standardized property type  (e.g., flat, Shop & Office).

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
        self.dynamic_prompt = self._build_dynamic_prompt()
        
        self.functions: Dict[str, Callable] = {
            "filter_properties": filter_properties
        }

        self.tools = [
            {
                "type": "function", 
                "function": {
                    "name": "filter_properties", 
                    "description": "Filter selected internal DB tables by any combination of project, location, city, and property type.", 
                    "parameters": {
                        "type": "object", 
                        "properties": {
                            "projects": {"type": "array", "items": {"type": "string"}},
                            "locations": {"type": "array", "items": {"type": "string"}},
                            "cities": {"type": "array", "items": {"type": "string"}},
                            "property_types": {"type": "array", "items": {"type": "string"}},
                            "preferred_dbs": {
                                "type": "array",
                                "items": {"type": "string", "enum": ["transactions", "projects", "listings", "amenities"]}
                            }
                        }
                    }
                }
            }
        ]
        
    def _build_dynamic_prompt(self) -> str:
        """Fetch schema from DB tables and build the source picker prompt."""
        try:
            with engine.connect() as conn:
                # Fetch DB Names
                db_rows = conn.execute(text("SELECT db_name_id, db_name FROM dim_db_name")).fetchall()
                db_map = {row.db_name_id: row.db_name for row in db_rows}
                
                # Fetch Columns with Meanings AND Data Types
                col_rows = conn.execute(text("""
                    SELECT db_name_id, column_name, column_meaning, column_data_type, db_name 
                    FROM column_name
                """)).fetchall()
                
                schema_info = ""
                for db_id, db_name in db_map.items():
                    db_cols = []
                    for row in col_rows:
                        if row.db_name_id == db_id:
                            # Include data type for better context
                            col_desc = f"{row.column_name} ({row.column_meaning}) [{row.column_data_type}]"
                            db_cols.append(col_desc)
                    
                    if db_cols:
                        cols_str = ", ".join(db_cols)
                        schema_info += f"**{db_name.upper()} DATABASE**: {cols_str}\n\n"
                    else:
                        schema_info += f"**{db_name.upper()} DATABASE**: No columns defined yet\n\n"
                
                if not schema_info:
                    return SOURCE_PICKER_PROMPT_TEMPLATE.format(
                        schema_info="No dynamic schema found. Fallback to default internal info."
                    )
                
                return SOURCE_PICKER_PROMPT_TEMPLATE.format(schema_info=schema_info)
                
        except Exception as e:
            print(f"Error building dynamic prompt: {e}")
            # Return fallback with error info
            return SOURCE_PICKER_PROMPT_TEMPLATE.format(
                schema_info=f"Error loading metadata: {str(e)}. Using fallback internal search."
            )

    def execute_stream(self, question: str):
        """Generator yielding SSE events as the agent reasons and acts."""
        self.metrics = AgentMetrics()

        # Step 0: Pick source
        yield f"data: {json.dumps({'type': 'start', 'content': f'Processing query: {question}'})}\n\n"
        yield f"data: {json.dumps({'type': 'trace', 'content': '🧠 Selecting best source (internal vs external)...'})}\n\n"

        try:
            source_resp = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": self.dynamic_prompt},
                    {"role": "user", "content": question}
                ],
                response_format={"type": "json_object"}
            )
            self.metrics.add_tokens(source_resp.usage)
            source_decision = json.loads(source_resp.choices[0].message.content or "{}")
        except Exception:
                source_decision = {"source": "INTERNAL_DATA", "reason": "Fallback to internal source."}

        source = source_decision.get("source", "INTERNAL_DATA")
        source_reason = source_decision.get("reason", "No reason provided.")
        preferred_dbs = source_decision.get("preferred_dbs") or ["transactions", "projects", "listings", "amenities"]
        preferred_dbs = [x for x in preferred_dbs if x in {"transactions", "projects", "listings", "amenities"}]
        if not preferred_dbs:
            preferred_dbs = ["transactions", "projects", "listings", "amenities"]
        yield f"data: {json.dumps({'type': 'trace_update', 'content': f' → {source}: {source_reason}'})}\n\n"
        if source == "INTERNAL_DATA":
            dbs_text = ", ".join(preferred_dbs)
            yield f"data: {json.dumps({'type': 'trace', 'content': f'🗂 Preferred DBs: {dbs_text}'})}\n\n"

        if source == "EXTERNAL_WEB":
            yield f"data: {json.dumps({'type': 'trace', 'content': '🌐 Using external web search tool...'})}\n\n"
            try:
                web_resp = self.client.responses.create(
                    model="gpt-4.1",
                    tools=[{"type": "web_search_preview"}],
                    input=f"Answer this real-estate query for India with concise bullet points and mention key sources: {question}"
                )
                answer_text = web_resp.output_text or "No external result."
                yield f"data: {json.dumps({'type': 'trace_finish', 'content': '✅ External search complete.'})}\n\n"
                for line in answer_text.split("\n"):
                    if line.strip():
                        yield f"data: {json.dumps({'type': 'report_chunk', 'content': line + '\\n'})}\n\n"
            except Exception as e:
                yield f"data: {json.dumps({'type': 'trace_update', 'content': f' → ❌ External search failed: {str(e)}'})}\n\n"

            yield f"data: {json.dumps({'type': 'done', 'metrics': self.metrics.finalize()})}\n\n"
            return

        messages = [
            {"role": "system", "content": FILTERING_TOOL_PROMPT},
            {"role": "user", "content": question}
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
                args["preferred_dbs"] = preferred_dbs
                
                yield f"data: {json.dumps({'type': 'trace', 'content': f'▶ {fn_name}({json.dumps(args)})'})}\n\n"
                    
                if fn_name in self.functions:
                    try:
                        start_t = time.time()
                        result = self.functions[fn_name](**args)
                        duration = time.time() - start_t
                        self.metrics.tools_called += 1
                        
                        yield f"data: {json.dumps({'type': 'trace_update', 'content': f' → ✅ {duration:.2f}s'})}\n\n"
                        yield f"data: {json.dumps({'type': 'trace_finish', 'content': '✅ Preparing workflow tree and filtered UI output...'})}\n\n"
                        
                        # Build the UI workflow string
                        tables_str = ", ".join(result.get("counts", {}).keys())
                        counts_str = ", ".join([f"{v} {k}" for k,v in result.get("counts", {}).items()])
                        
                        workflow_md = f"""### Execution Workflow
```mermaid
graph TD;
    classDef default fill:#f9fafb,stroke:#d1d5db,stroke-width:1px,color:#1f2937,rx:8,ry:8;
    classDef router fill:#eff6ff,stroke:#3b82f6,stroke-width:2px,color:#1e3a8a,rx:8,ry:8;
    classDef source fill:#f0fdf4,stroke:#22c55e,stroke-width:2px,color:#14532d,rx:8,ry:8;
    classDef tool fill:#faf5ff,stroke:#a855f7,stroke-width:2px,color:#581c87,rx:8,ry:8;
    classDef db fill:#fff7ed,stroke:#f97316,stroke-width:2px,color:#7c2d12,rx:8,ry:8;

    UQ["🗣️ User Query:<br><b>'{question}'</b>"]:::default --> Router["🧠 Source Picker Agent"]:::router
    Router --> Src["📂 Selected Source:<br><b>{source}</b>"]:::source
    Src --> Reason["💡 Reasoning:<br><i>{source_reason.replace('"', "'")}</i>"]:::source
    Reason --> DBPick["🗂️ Preferred DBs:<br><b>{", ".join(preferred_dbs)}</b>"]:::db
    DBPick --> Tool["⚡ Filter Tool:<br><b>{fn_name}</b>"]:::tool
    Tool --> Args["🎯 Filter Args:<br><i>{json.dumps(args).replace('"', "'")}</i>"]:::tool
    Args --> DBSources["🔍 Filtered DB Data:<br><b>{tables_str}</b>"]:::db
    DBSources --> FinalCounts["📊 Filtered Results:<br><b>{counts_str}</b>"]:::default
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
