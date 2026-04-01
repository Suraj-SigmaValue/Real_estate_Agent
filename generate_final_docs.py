from fpdf import FPDF
import os
import datetime

class UpdatedProjectDocPDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, 'Real Estate Agent - Final Filtering Architecture Documentation', align='C')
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

    def body_text(self, text):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(40, 40, 50)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def list_item(self, text):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(40, 40, 50)
        self.cell(5, 5.5, "-", align='R')
        self.multi_cell(0, 5.5, text)
        self.ln(1)


def generate():
    pdf = UpdatedProjectDocPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ===== COVER PAGE =====
    pdf.add_page()
    pdf.ln(50)
    pdf.set_font('Helvetica', 'B', 28)
    pdf.set_text_color(20, 20, 30)
    pdf.cell(0, 15, 'Real Estate Agent', align='C')
    pdf.ln(12)
    pdf.set_font('Helvetica', '', 14)
    pdf.set_text_color(100, 100, 110)
    pdf.cell(0, 8, 'Final Backend Refactor & Filtering Architecture', align='C')
    pdf.ln(20)
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(59, 130, 246)
    pdf.cell(0, 6, 'PostgreSQL Integration | Custom Filters | UI Pipeline Optimization', align='C')
    pdf.ln(30)
    pdf.set_font('Helvetica', 'I', 9)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 6, f'Generated: {datetime.datetime.now().strftime("%d %B %Y, %I:%M %p")}', align='C')
    pdf.ln(6)
    pdf.cell(0, 6, 'Final Documentation', align='C')

    # ===== SECTION 1 =====
    pdf.add_page()
    pdf.section_title('1. Database Migration & Schema Enhancements')
    pdf.body_text('The application was successfully migrated from SQLite to a centralized PostgreSQL pipeline containing the 4 primary generic databases (transactions, projects, listings, amenities).')
    pdf.sub_title('A. Resolving PostgreSQL Type Mismatches')
    pdf.body_text('During integration, multiple tools crashed due to "Unknown PG numeric type: 25" and "1043" errors. These were resolved by:')
    pdf.list_item('Auditing the PostgreSQL schema to identify columns imported as VARCHAR or TEXT types under the hood due to dirty data patterns in the source CSVs.')
    pdf.list_item('Redefining the SQLAlchemy ORM models (models.py) to accurately cast fields like total_units, booked_units, and super_area to String.')
    pdf.list_item('Updating internal math functions to dynamically use float() and int() casting inside the backend when doing subtractive calculations across these attributes.')

    pdf.sub_title('B. Entity Standardizations')
    pdf.body_text('We also audited column structures across schemas to prevent UndefinedColumn errors:')
    pdf.list_item('Renamed table mapping logic to align with pluralized standard PostgreSQL instances (listing -> listings, amenity -> amenities).')
    pdf.list_item('Updated internal location constraints (village_name -> registered_document_village_name).')
    pdf.list_item('Stripped irrelevant mock fields from the Amenities tool.')

    # ===== SECTION 2 =====
    pdf.add_page()
    pdf.section_title('2. The Refactored Filtering Engine')
    pdf.body_text('All 19 legacy ad-hoc reasoning tools were permanently phased out. The system has been modularized to act as a strict data router built on PostgreSQL context.')
    
    pdf.sub_title('A. 4 Master Filter Modules')
    pdf.body_text('The agent explicitly utilizes four tools found in tools/filters.py, dynamically distributing the user parameter via ILIKE fuzzy searches across all 4 databases simultaneously:')
    pdf.list_item('filter_by_project(project_name)')
    pdf.list_item('filter_by_location(location_name)')
    pdf.list_item('filter_by_city(city_name)')
    pdf.list_item('filter_by_property_type(property_type)')
    
    pdf.sub_title('B. True SQL Bounds & UI Thresholds')
    pdf.body_text('Operating on ~3 Million data points, the filtering layer natively utilizes .count() trace statements to track exact volumetric findings while using .limit(5) selection caps natively inside PostgreSQL logic to safely retrieve headers without breaking heap memory thresholds.')

    # ===== SECTION 3 =====
    pdf.add_page()
    pdf.section_title('3. ReAct Loop & UI Visualization Overhaul')
    pdf.body_text('Streaming tens of thousands of parsed JSON arrays back into the Frontend dynamically crashed the UI DOM structure. We completely redesigned the pipeline to handle heavy object routing natively:')
    
    pdf.sub_title('A. Bypassing LLM Report Synthesis')
    pdf.body_text('The ReAct reasoning loop (in react_agent.py) now completely skips post-processing. The Engine determines user intent, binds the function parameter, and executes the filter natively inside python before immediately halting generation.')
    
    pdf.sub_title('B. Server-Sent-Event (SSE) Chunk Rendering')
    pdf.body_text('To prevent the client UI from freezing due to incremental character typing iterations, we disabled sleep cycles and formatted the output using newline-delimited chunks. The generator constructs a native Mermaid Markdown layout on the fly, visualizing the execution trace graph perfectly against the unadulterated payload strings extracted from PostgreSQL mappings.')

    pdf.ln(10)
    pdf.set_font('Helvetica', 'I', 10)
    pdf.cell(0, 10, '--- End of Final Report ---', align='C')

    output_path = os.path.join(os.path.dirname(__file__), 'Updates_Final_Documentation.pdf')
    pdf.output(output_path)
    print(f"\nPDF generated successfully: {output_path}")

if __name__ == "__main__":
    generate()
