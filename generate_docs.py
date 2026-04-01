"""
PDF Documentation Generator
Generates a comprehensive PDF document of the entire project.
Run: venv\Scripts\python.exe generate_docs.py
Requires: pip install fpdf2
"""

from fpdf import FPDF
import os
import datetime

class ProjectDocPDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, 'Real Estate Intelligence Agent - Technical Documentation', align='C')
        self.ln(4)
        self.set_draw_color(59, 130, 246)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(6)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', align='C')

    def section_title(self, title):
        self.set_font('Helvetica', 'B', 16)
        self.set_text_color(20, 20, 30)
        self.ln(4)
        self.cell(0, 10, title)
        self.ln(8)

    def sub_title(self, title):
        self.set_font('Helvetica', 'B', 12)
        self.set_text_color(59, 130, 246)
        self.ln(2)
        self.cell(0, 8, title)
        self.ln(6)

    def sub_sub_title(self, title):
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(80, 80, 90)
        self.cell(0, 7, title)
        self.ln(5)

    def body_text(self, text):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(40, 40, 50)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def code_block(self, text):
        self.set_font('Courier', '', 8.5)
        self.set_fill_color(240, 240, 245)
        self.set_text_color(30, 30, 40)
        x = self.get_x()
        self.multi_cell(0, 4.5, text, fill=True)
        self.ln(2)

    def table_header(self, cols, widths):
        self.set_font('Helvetica', 'B', 8.5)
        self.set_fill_color(59, 130, 246)
        self.set_text_color(255, 255, 255)
        for i, col in enumerate(cols):
            self.cell(widths[i], 7, col, border=1, fill=True, align='C')
        self.ln()

    def table_row(self, cols, widths):
        self.set_font('Helvetica', '', 8)
        self.set_text_color(40, 40, 50)
        self.set_fill_color(248, 248, 252)
        for i, col in enumerate(cols):
            self.cell(widths[i], 6, str(col)[:40], border=1, align='L')
        self.ln()

def generate():
    pdf = ProjectDocPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ===== COVER PAGE =====
    pdf.add_page()
    pdf.ln(50)
    pdf.set_font('Helvetica', 'B', 28)
    pdf.set_text_color(20, 20, 30)
    pdf.cell(0, 15, 'Real Estate Intelligence Agent', align='C')
    pdf.ln(12)
    pdf.set_font('Helvetica', '', 14)
    pdf.set_text_color(100, 100, 110)
    pdf.cell(0, 8, 'Complete Technical Documentation', align='C')
    pdf.ln(20)
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(59, 130, 246)
    pdf.cell(0, 6, 'AI-Powered Property Valuation using ReAct Reasoning', align='C')
    pdf.ln(6)
    pdf.cell(0, 6, '19 Specialized Tools | 4 Databases | GPT-4o Engine', align='C')
    pdf.ln(30)
    pdf.set_font('Helvetica', 'I', 9)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 6, f'Generated: {datetime.datetime.now().strftime("%d %B %Y, %I:%M %p")}', align='C')
    pdf.ln(6)
    pdf.cell(0, 6, 'Version 3.0 - Text-to-SQL Intelligence Edition', align='C')

    # ===== TABLE OF CONTENTS =====
    pdf.add_page()
    pdf.section_title('Table of Contents')
    toc = [
        '1. Project Overview',
        '2. System Architecture',
        '3. Folder Structure',
        '4. Database Architecture (4 Databases)',
        '   4.1 DB1 - Transactions (IGR)',
        '   4.2 DB2 - Projects (RERA)',
        '   4.3 DB3 - Listings (Portals)',
        '   4.4 DB4 - Amenities (Infrastructure)',
        '5. Mock Data Summary',
        '6. All 19 Tools - Detailed Explanation',
        '   6.1 DB1 Tools (6 tools)',
        '   6.2 DB2 Tools (3 tools)',
        '   6.3 DB3 Tools (2 tools)',
        '   6.4 DB4 Tools (1 tool)',
        '   6.5 Calculator Tools (3 tools)',
        '   6.6 Web Search Tools (2 tools)',
        '   6.7 Text-to-SQL Smart Query (1 tool)',
        '   6.8 Synthesize Report (1 tool)',
        '7. Advanced Intelligence Features',
        '   7.1 Query Classifier',
        '   7.2 Smart Caching',
        '   7.3 Confidence Scoring',
        '   7.4 Fuzzy Name Matching',
        '8. ReAct Agent Loop',
        '9. 4 Valuation Methodologies',
        '10. API Endpoints & Streaming',
        '11. Frontend Dashboard',
        '12. How to Run',
        '13. Current Status',
    ]
    for item in toc:
        pdf.body_text(item)

    # ===== 1. PROJECT OVERVIEW =====
    pdf.add_page()
    pdf.section_title('1. Project Overview')
    pdf.body_text(
        'This is an AI-powered Real Estate Valuation Agent built for the Indian property market. '
        'Instead of a rigid pipeline where data flows in a fixed order, we built a reasoning agent '
        'that thinks like a human analyst.'
    )
    pdf.body_text(
        'When you ask a question like "What is the valuation of VTP Bellissimo?", the agent: '
        '(1) Plans which databases and tools it needs, '
        '(2) Executes tool calls one by one, '
        '(3) Observes results and adapts, '
        '(4) Synthesizes everything into a clean markdown report.'
    )
    pdf.body_text(
        'This architecture is called the ReAct loop (Reason -> Act -> Observe -> Repeat), '
        'inspired by modern AI coding assistants like Cursor.'
    )

    # ===== 2. SYSTEM ARCHITECTURE =====
    pdf.add_page()
    pdf.section_title('2. System Architecture')
    pdf.body_text('The system consists of 4 major layers:')
    pdf.body_text(
        'Layer 1: FRONTEND - Split-pane analytical dashboard (HTML/CSS/JS)\n'
        '  - Left panel: Real-time execution trace\n'
        '  - Right panel: Streaming markdown report\n'
        '  - Bottom: Query input bar'
    )
    pdf.body_text(
        'Layer 2: API SERVER - FastAPI with Server-Sent Events (SSE)\n'
        '  - Endpoint: /ask_stream streams the agent trace and report\n'
        '  - CORS enabled for cross-origin requests'
    )
    pdf.body_text(
        'Layer 3: AGENT BRAIN - Custom ReAct loop powered by GPT-4o\n'
        '  - Query Classifier preprocesses user intent\n'
        '  - Smart Cache avoids redundant DB calls\n'
        '  - Confidence Scorer grades output reliability\n'
        '  - 19 tools registered via OpenAI function calling\n'
        '  - Text-to-SQL engine for unlimited question flexibility'
    )
    pdf.body_text(
        'Layer 4: DATA LAYER - SQLite database with 4 tables\n'
        '  - SQLAlchemy ORM for type-safe queries\n'
        '  - Haversine formula for geo-spatial proximity\n'
        '  - difflib for fuzzy name matching'
    )

    # ===== 3. FOLDER STRUCTURE =====
    pdf.add_page()
    pdf.section_title('3. Folder Structure')
    pdf.code_block(
        'E:\\Real estate valuation agent\\\n'
        '|\n'
        '+-- backend/\n'
        '|   +-- main.py                 (FastAPI server)\n'
        '|   +-- agent/\n'
        '|   |   +-- react_agent.py      (ReAct reasoning loop)\n'
        '|   |   +-- query_classifier.py (Intent classification)\n'
        '|   |   +-- cache.py            (Smart caching layer)\n'
        '|   |   +-- confidence.py       (Confidence scoring)\n'
        '|   |   +-- .env                (API keys)\n'
        '|   +-- database/\n'
        '|   |   +-- models.py           (4 DB table schemas)\n'
        '|   |   +-- db.py               (SQLite connection)\n'
        '|   |   +-- seed_data.py        (Mock data generator)\n'
        '|   +-- tools/\n'
        '|       +-- db1_tools.py        (6 transaction tools)\n'
        '|       +-- db2_tools.py        (3 RERA tools)\n'
        '|       +-- db3_tools.py        (2 listing tools)\n'
        '|       +-- db4_tools.py        (1 amenity tool)\n'
        '|       +-- calculators.py      (3 math tools)\n'
        '|       +-- search_tools.py     (2 web search tools)\n'
        '|       +-- smart_query.py      (Text-to-SQL engine)\n'
        '|       +-- db_read.py          (DB viewer utility)\n'
        '|\n'
        '+-- frontend/\n'
        '|   +-- index.html              (Dashboard layout)\n'
        '|   +-- index.css               (Premium dark theme)\n'
        '|   +-- app.js                  (SSE handler)\n'
        '|\n'
        '+-- real_estate.db              (SQLite database)\n'
        '+-- requirements.txt\n'
        '+-- generate_docs.py            (This PDF generator)\n'
    )

    # ===== 4. DATABASE ARCHITECTURE =====
    pdf.add_page()
    pdf.section_title('4. Database Architecture')
    pdf.body_text(
        'We use SQLite (a lightweight file-based database) via SQLAlchemy ORM. '
        'The database file is real_estate.db at the project root. '
        'Schema is defined in models.py using Python classes that map to SQL tables. '
        'When seed_data.py runs, it calls init_db() which creates all tables automatically.'
    )

    # DB1
    pdf.sub_title('4.1 DB1 - Transactions (IGR Data)')
    pdf.body_text('Table: db1_transactions | Source: Sub-Registrar Office (IGR) | Rows: 75')
    w = [35, 25, 130]
    pdf.table_header(['Column', 'Type', 'Description'], w)
    db1_cols = [
        ('project_name', 'String', 'Name of the project'),
        ('agreement_price', 'Float', 'Actual transaction price in INR'),
        ('guideline_value', 'Float', 'Government assessed value in INR'),
        ('gross_carpet_area_sq_ft', 'Integer', 'Carpet area in square feet'),
        ('price_per_sq_ft', 'Integer', 'Rate per square foot'),
        ('unit_configuration', 'String', 'BHK type (1BHK, 2BHK, 3BHK, 4BHK)'),
        ('transaction_date', 'Date', 'When the deal was registered'),
        ('sale_type', 'String', 'Primary (new) or Secondary (resale)'),
        ('project_latitude', 'Float', 'GPS latitude of the project'),
        ('project_longitude', 'Float', 'GPS longitude of the project'),
        ('is_duplicate', 'String', 'Duplicate flag (Yes/No)'),
        ('micro_market', 'String', 'Sub-area (Hinjewadi, Wakad, etc.)'),
    ]
    for c in db1_cols:
        pdf.table_row(c, w)

    # DB2
    pdf.ln(4)
    pdf.sub_title('4.2 DB2 - Projects (RERA Data)')
    pdf.body_text('Table: db2_projects | Source: MahaRERA portal | Rows: 5')
    pdf.table_header(['Column', 'Type', 'Description'], w)
    db2_cols = [
        ('project_name', 'String', 'Marketing name'),
        ('project_registration_id', 'String', 'RERA ID (e.g., P3900003)'),
        ('organization_name', 'String', 'Developer company'),
        ('total_units', 'Integer', 'Total apartments'),
        ('booked_units', 'Integer', 'Units sold'),
        ('construction_status', 'String', 'Under Construction / Completed'),
        ('approval_status', 'String', 'RERA approval status'),
        ('encumbrance_status', 'String', 'Legal title status (Clear = OK)'),
    ]
    for c in db2_cols:
        pdf.table_row(c, w)

    # DB3
    pdf.ln(4)
    pdf.sub_title('4.3 DB3 - Listings (Portal Data)')
    pdf.body_text('Table: db3_listings | Source: MagicBricks, 99acres | Rows: 25')
    pdf.table_header(['Column', 'Type', 'Description'], w)
    db3_cols = [
        ('project_name', 'String', 'Project name'),
        ('listing_price', 'Integer', 'Asking price in INR'),
        ('listing_type', 'String', 'sale or rent'),
        ('unit_configuration', 'String', 'BHK type'),
        ('super_area', 'Float', 'Total saleable area in sqft'),
        ('furnishing_status', 'String', 'Furnished / Unfurnished'),
    ]
    for c in db3_cols:
        pdf.table_row(c, w)

    # DB4
    pdf.ln(4)
    pdf.sub_title('4.4 DB4 - Amenities (Infrastructure)')
    pdf.body_text('Table: db4_amenities | Source: Google Maps | Rows: 25')
    pdf.table_header(['Column', 'Type', 'Description'], w)
    db4_cols = [
        ('amenity_name', 'String', 'Name (e.g., Hinjewadi Metro)'),
        ('amenity_category', 'String', 'metro, hospital, college, it_park, mall'),
        ('amenity_latitude', 'Float', 'GPS latitude'),
        ('amenity_longitude', 'Float', 'GPS longitude'),
        ('is_operational', 'Boolean', 'Currently open or under construction'),
        ('rating', 'Float', 'User rating (3.5 to 5.0)'),
    ]
    for c in db4_cols:
        pdf.table_row(c, w)

    # ===== 5. MOCK DATA =====
    pdf.add_page()
    pdf.section_title('5. Mock Data Summary')
    pdf.body_text('We seeded 5 real Pune/Thane projects with realistic data:')
    w2 = [8, 45, 20, 25, 22, 22, 20, 20, 20]
    pdf.table_header(['#', 'Project', 'City', 'Micro Market', 'Lat', 'Lng', 'Txns', 'Lists', 'Amens'], w2)
    projects = [
        ('1', 'VTP Bellissimo', 'Pune', 'Hinjewadi', '18.59', '73.74', '15', '5', '5'),
        ('2', 'Godrej Nirvaan', 'Thane', 'Kalyan', '19.23', '73.01', '15', '5', '5'),
        ('3', 'Kolte Patil Life Republic', 'Pune', 'Hinjewadi', '18.62', '73.72', '15', '5', '5'),
        ('4', 'Puranik City Reserva', 'Pune', 'Wakad', '18.67', '73.74', '15', '5', '5'),
        ('5', 'Jai Ganesh Vision', 'Pune', 'Akurdi', '18.63', '73.78', '15', '5', '5'),
    ]
    for p in projects:
        pdf.table_row(p, w2)

    # ===== 6. ALL 18 TOOLS =====
    pdf.add_page()
    pdf.section_title('6. All 19 Tools - Detailed Explanation')

    tools_data = [
        ('6.1', 'DB1 Tools (Transaction Database)', [
            ('db_get_project_info(project_name)',
             'Returns average transaction price, total transactions, and GPS coordinates.',
             'SQL AVG() and COUNT() on db1_transactions. Uses difflib fuzzy matching to auto-correct typos.'),
            ('db_get_nearby_comparables(lat, lng, radius_km)',
             'Finds all projects within a given radius of a GPS point.',
             'Creates a bounding box (1 degree = 111km), filters candidates, then applies exact Haversine formula.'),
            ('db_price_per_sqm(project_name)',
             'Breaks down price per sqft by BHK configuration.',
             'SQL GROUP BY unit_configuration with AVG(), MIN(), MAX() on price_per_sq_ft.'),
            ('db_guideline_value(project_name)',
             'Compares government guideline value against actual market price.',
             'premium_pct = ((market - govt) / govt) x 100'),
            ('db_time_series(location_or_project)',
             'Shows year-over-year price changes.',
             'SQL GROUP BY year with AVG price and COUNT volume per year.'),
            ('db_aggregate_query(group_by)',
             'Flexible top-N analytics on any column.',
             'Dynamic SQL GROUP BY on project_name, micro_market, etc. Top 10 by volume.'),
        ]),
        ('6.2', 'DB2 Tools (RERA/Project Database)', [
            ('db_project_rera_info(project_name)',
             'Returns RERA ID, approval status, encumbrance, developer name.',
             'Lookup on db2_projects with fuzzy name matching.'),
            ('db_inventory_status(project_name)',
             'Shows total, booked, and unsold units.',
             'unsold = total_units - booked_units. % sold = (booked/total) x 100.'),
            ('db_developer_portfolio(developer_name)',
             'Lists all projects by a developer.',
             'Filters db2_projects by organization_individual_name with fuzzy matching.'),
        ]),
        ('6.3', 'DB3 Tools (Listing/Portal Database)', [
            ('db_listing_prices(project_name)',
             'Returns current sale listing prices with BHK breakdown.',
             'Filters db3_listings where listing_type=sale, aggregates by unit_configuration.'),
            ('db_rental_listing(project_name)',
             'Returns rental listing data (monthly rent range).',
             'Filters db3_listings where listing_type=rent.'),
        ]),
        ('6.4', 'DB4 Tools (Amenity Database)', [
            ('db_nearby_amenities(lat, lng, radius_km)',
             'Finds infrastructure points within radius.',
             'Haversine bounding-box + exact distance. Groups by category and sorts by distance.'),
        ]),
        ('6.5', 'Calculator Tools (Pure Math)', [
            ('db_stamp_duty_calc(property_value)',
             'Calculates Maharashtra stamp duty charges.',
             '5% stamp duty + 1% metro cess + 1% registration (capped at 30K) = ~7% total.'),
            ('db_rental_yield(property_price, monthly_rent)',
             'Calculates gross rental yield percentage.',
             'gross_yield = (monthly_rent x 12) / property_price x 100'),
            ('db_location_score(lat, lng)',
             'Generates a weighted location score (0-100).',
             'Calls db_nearby_amenities internally. Weights: Metro x3, IT x3, School x2, Hospital x2.'),
        ]),
        ('6.6', 'Web Search Tools (GPT-4o)', [
            ('web_search_listing(project_name, location, ...)',
             'Uses GPT-4o to generate current listing price estimates.',
             'Structured prompt to GPT-4o returning JSON with price ranges and portal sources.'),
            ('web_search_trends(location)',
             'Gets market sentiment and YoY price trends.',
             'GPT-4o prompt for sentiment, YoY % change, infrastructure news.'),
        ]),
        ('6.7', 'Text-to-SQL Smart Query (smart_query.py)', [
            ('db_smart_query(question)',
             'The MOST POWERFUL tool. Converts ANY natural language question into SQL and executes it.',
             'Sends the full DB schema + user question to GPT-4o. GPT-4o generates a safe SELECT query. '
             'Python validates it (blocks INSERT/DELETE/DROP), executes against SQLite, returns rows. '
             'This single tool handles infinite question types that no specialized tool can cover. '
             'Examples: latest transaction, most expensive deal, all 3BHK above 1 crore, etc.'),
        ]),
        ('6.8', 'Synthesize Report', [
            ('synthesize_report(final_report_markdown)',
             'The STOP signal. Agent calls this with its final markdown report.',
             'Not a real function - handled in the loop. Breaks the loop and streams report to frontend.'),
        ]),
    ]

    for section_num, section_title, tools in tools_data:
        pdf.sub_title(f'{section_num} {section_title}')
        for tool_name, description, logic in tools:
            pdf.sub_sub_title(tool_name)
            pdf.body_text(f'What it does: {description}')
            pdf.body_text(f'Logic: {logic}')
            pdf.ln(1)

    # ===== 7. ADVANCED INTELLIGENCE =====
    pdf.add_page()
    pdf.section_title('7. Advanced Intelligence Features')

    pdf.sub_title('7.1 Query Classifier (query_classifier.py)')
    pdf.body_text(
        'Before the agent even starts reasoning, a lightweight Python preprocessor analyzes the user query: '
        '(1) Classifies intent into categories: valuation, comparison, due_diligence, market_trends, calculator, infrastructure, general. '
        '(2) Extracts project names and location entities using keyword matching. '
        '(3) Detects BHK configurations and budget numbers using regex. '
        '(4) Detects comparison mode (vs, compare, between). '
        '(5) Enriches the prompt with structured metadata for GPT-4o.'
    )

    pdf.sub_title('7.2 Smart Caching (cache.py)')
    pdf.body_text(
        'A TTL-based in-memory cache that prevents redundant database calls within the same session. '
        'If the agent calls db_get_project_info("VTP Bellissimo") twice, the second call returns '
        'instantly from cache. Uses MD5 hashing of function name + arguments as cache keys. '
        'Default TTL: 300 seconds (5 minutes). Tracks hit/miss statistics.'
    )

    pdf.sub_title('7.3 Confidence Scoring (confidence.py)')
    pdf.body_text(
        'After the agent finishes gathering data, a confidence scorer evaluates the reliability '
        'of the output based on: (1) Number of transaction data points in DB1, '
        '(2) RERA approval status from DB2, (3) Number of portal listings in DB3, '
        '(4) Availability of amenity data from DB4, (5) Whether web search was used (lower confidence). '
        'Produces a letter grade (A/B/C/D) and percentage score appended to every report.'
    )

    pdf.sub_title('7.4 Fuzzy Name Matching')
    pdf.body_text(
        'Every tool that accepts a project_name runs this process BEFORE querying SQL: '
        '(1) Fetch all distinct project names from the database. '
        '(2) Check if user input is a substring of any name (case-insensitive). '
        '(3) If not, use Python difflib.get_close_matches() with cutoff=0.4 to find the closest match. '
        '(4) Use the resolved name in the SQL query. '
        'Example: "vtp bellesimo" -> auto-corrects to "VTP Bellissimo".'
    )

    # ===== 8. REACT AGENT LOOP =====
    pdf.add_page()
    pdf.section_title('8. ReAct Agent Loop')
    pdf.body_text('The agent follows this exact flow for every query:')
    steps = [
        '1. User sends a question via the frontend',
        '2. Query Classifier preprocesses: extracts intent, entities, enriches prompt',
        '3. System prompt is loaded with 19 tool definitions and valuation methodology rules',
        '4. GPT-4o reasons and decides which tool to call first',
        '5. Tool executes (with cache check) and returns JSON data',
        '6. Result is sent back to GPT-4o as context',
        '7. GPT-4o decides: call another tool OR call synthesize_report',
        '8. Repeat steps 4-7 (max 15 iterations)',
        '9. When synthesize_report is called, the loop breaks',
        '10. Confidence score is appended to the report',
        '11. Report is streamed word-by-word to the frontend via SSE',
    ]
    for s in steps:
        pdf.body_text(s)

    pdf.body_text(
        'Safety measures: (a) Max 15 iterations prevents infinite loops. '
        '(b) If GPT-4o replies conversationally without calling tools, the engine treats it as the final '
        'report and stops immediately. (c) If any tool crashes, the error is sent back to GPT-4o so it can adapt.'
    )

    # ===== 9. VALUATION METHODOLOGIES =====
    pdf.section_title('9. Four Valuation Methodologies')
    w3 = [40, 55, 95]
    pdf.table_header(['Methodology', 'Tools Used', 'How It Works'], w3)
    methods = [
        ('Comparable Sales', 'db_get_nearby_comparables', 'Finds similar projects nearby, compares PSF'),
        ('Income Approach', 'db_rental_listing + yield', 'Calculates investment returns from rental data'),
        ('Cost Approach', 'db_guideline_value', 'Compares govt valuation vs actual market price'),
        ('Market Approach', 'db_listing_prices + web', 'Current asking prices from portals and web'),
    ]
    for m in methods:
        pdf.table_row(m, w3)

    # ===== 10. API =====
    pdf.add_page()
    pdf.section_title('10. API Endpoints & Streaming')
    pdf.body_text('Framework: FastAPI | Server: Uvicorn | Port: 8000')
    w4 = [50, 20, 120]
    pdf.table_header(['Endpoint', 'Method', 'Description'], w4)
    endpoints = [
        ('/', 'GET', 'Welcome message'),
        ('/health', 'GET', 'Server status check'),
        ('/ask_stream?question=...', 'GET', 'Streams agent trace + report via SSE'),
        ('/ui', 'GET', 'Serves the frontend dashboard'),
    ]
    for e in endpoints:
        pdf.table_row(e, w4)

    pdf.ln(4)
    pdf.sub_title('SSE Event Types')
    w5 = [35, 60, 95]
    pdf.table_header(['Event Type', 'When Sent', 'Content'], w5)
    events = [
        ('start', 'Agent begins', 'Query classification result'),
        ('trace', 'Tool starts', 'Function name + arguments'),
        ('trace_update', 'Tool finishes', 'Duration or error'),
        ('trace_finish', 'All tools done', 'Synthesizing message'),
        ('report_chunk', 'During streaming', 'One word at a time'),
        ('done', 'Session complete', 'Metrics (duration, tokens, cost)'),
    ]
    for ev in events:
        pdf.table_row(ev, w5)

    # ===== 11. FRONTEND =====
    pdf.add_page()
    pdf.section_title('11. Frontend Dashboard')
    pdf.body_text(
        'The frontend is a split-pane analytical workspace built with pure vanilla HTML, CSS, and JavaScript. '
        'No frameworks are used to keep the bundle size minimal and performance fast.'
    )
    w6 = [35, 30, 125]
    pdf.table_header(['Section', 'Position', 'Purpose'], w6)
    ui_parts = [
        ('Top Bar', 'Top', 'Brand logo, GPT-4o status, DB1-DB4 chips'),
        ('Left Panel', 'Left 420px', 'Execution trace with step icons and timing'),
        ('Right Panel', 'Right flex', 'Markdown report with streaming cursor'),
        ('Bottom Bar', 'Bottom', 'Query input + example cards'),
    ]
    for u in ui_parts:
        pdf.table_row(u, w6)

    pdf.ln(4)
    pdf.body_text(
        'Technologies: HTML5/CSS3/ES6 JavaScript, marked.js (CDN) for markdown rendering, '
        'EventSource API for SSE streams, Inter + JetBrains Mono (Google Fonts).'
    )

    # ===== 12. HOW TO RUN =====
    pdf.add_page()
    pdf.section_title('12. How to Run')
    pdf.sub_title('First Time Setup')
    pdf.code_block('cd "E:\\Real estate valuation agent"\npython -m venv venv\nvenv\\Scripts\\activate\npip install -r requirements.txt')
    pdf.sub_title('Seed the Database')
    pdf.code_block('venv\\Scripts\\python.exe backend\\database\\seed_data.py')
    pdf.sub_title('Start the Server')
    pdf.code_block('venv\\Scripts\\python.exe -m uvicorn backend.main:app --reload')
    pdf.sub_title('Open the Dashboard')
    pdf.body_text('Navigate to http://127.0.0.1:8000/ui in your browser.')
    pdf.sub_title('View Raw Database')
    pdf.code_block('venv\\Scripts\\python.exe backend\\tools\\db_read.py')

    # ===== 13. CURRENT STATUS =====
    pdf.add_page()
    pdf.section_title('13. Current Status')
    w7 = [100, 25, 65]
    pdf.table_header(['Component', 'Status', 'Details'], w7)
    status = [
        ('Database schema (4 tables)', 'DONE', 'models.py'),
        ('Mock data seeding', 'DONE', '5 proj, 75 txn, 25 list, 25 amen'),
        ('DB1 tools (6 tools)', 'DONE', 'With fuzzy matching'),
        ('DB2 tools (3 tools)', 'DONE', 'With fuzzy matching'),
        ('DB3 tools (2 tools)', 'DONE', 'With fuzzy matching'),
        ('DB4 tools (1 tool)', 'DONE', 'With Haversine'),
        ('Calculator tools (3 tools)', 'DONE', 'Stamp duty, yield, score'),
        ('Web search tools (2 tools)', 'DONE', 'GPT-4o powered'),
        ('Query Classifier', 'DONE', 'Intent + entity extraction'),
        ('Smart Caching', 'DONE', 'TTL-based, MD5 keys'),
        ('Confidence Scoring', 'DONE', 'A/B/C/D grading'),
        ('ReAct agent loop', 'DONE', 'With infinite-loop fix'),
        ('FastAPI streaming API', 'DONE', 'SSE endpoint'),
        ('Split-pane frontend', 'DONE', 'Analytical dashboard'),
        ('Fuzzy name matching', 'DONE', 'difflib'),
        ('Text-to-SQL smart query', 'DONE', 'GPT-4o generates SQL'),
        ('Total tools registered', '19', 'All functional'),
    ]
    for s in status:
        pdf.table_row(s, w7)

    # Save
    output_path = os.path.join(os.path.dirname(__file__), 'Project_Documentation.pdf')
    pdf.output(output_path)
    print(f"\nPDF generated successfully: {output_path}")
    print(f"Total pages: {pdf.page_no()}")

if __name__ == "__main__":
    generate()
