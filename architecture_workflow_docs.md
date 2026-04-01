# Real Estate Agent Workflow Documentation


---

## The Concept: "Single-Turn Unified Filtering & Pure AI Logic"

Previously, agents might act in multiple steps or rely on hard-coded Python rules to guess what a user wants. To maximize flexibility and speed, the architecture has been upgraded to a **100% LLM-Driven Single-Turn** approach.

The AI looks at your question exactly once, understands your intent, intelligently selects the right databases based on your words, grabs every single filter condition it can find, and retrieves data from the PostgreSQL database in one massive, combined swoop. Not a single strict Python rule dictates how words match to columns—it's all true Native AI understanding!

---

## Step-by-Step Workflow

1. **User Asks a Question**

   - *Example:* "I want to live in Thane, how much is the property rate?"
2. **Source Picker Agent (The AI Router)**

   - Before doing anything complex, the system directly asks a lightweight GPT-4o model to analyze your question against the complete Database Schema.
   - It decides whether the answer can be found in **INTERNAL_DATA** (the PostgreSQL DB) or if it needs **EXTERNAL_WEB** (news, fresh Google searches).
   - It intelligently identifies the `preferred_dbs` (`transactions`, `projects`, `listings`, or `amenities`). For example, if you ask for "rates," the AI naturally infers that the `transactions` table contains crucial rate data like `price_per_sq_ft_gross_carpet` and selects it.
   - It also generates a **Reasoning**, explicitly stating exactly which user words matched which specific DB column names to provide 100% transparency.
3. **AI Entity Extraction (OpenAI GPT-4o)**

   - The user's question, along with the Selected Source decision from Step 2, is sent to the main GPT-4o agent.
   - It extracts four specific things from your text:
     1. `cities`: Broad metropolitans (e.g., ["Thane"])
     2. `locations`: Neighborhoods (e.g., ["Baner", "Kiwale"])
     3. `projects`: Building names
     4. `property_types`: Flat, villa, etc. (e.g., ["flat"])
4. **The Tool Execution (The Database Query)**

   - The AI passes those extracted arrays into the **`filter_properties`** tool.
   - The application looks up exactly what is needed using SQLAlchemy, counts the total results, captures 5 sample records for each matching database, and closes the connection instantly.
5. **Streaming to the User Interface**

   - The application streams every thought (e.g., "🧠 Selecting best source...") back to the frontend using Server-Sent Events (SSE).
   - Finally, it displays an **Emoji-Rich, Stylized Mermaid Diagram** on the frontend UI showing the exact visual path your query took—including the exact extraction reasoning the AI used—and prints out the JSON results instantly.

---

## Tool Explanations (in Simple Language)

Currently, the AI agent relies on one massive, unified "super tool" rather than dozens of small, fragile ones.

### The Source Picker Agent (LLM Router)

**What it does:**
Instead of hardcoding a list of synonyms in Python (which breaks easily), the agent feeds your raw database schema definitions directly to GPT-4o. The language model intelligently decides which databases are most relevant to answer your question.

**Example Scenario:**

- **User Query:** *"Give me amenity of bangalore"*
- **What the AI Router Does:** It notices the word "amenity" conceptually matches the `amenity_name` column in DB4. It assigns `preferred_dbs = ["amenities"]` and passes the reason: "Matched 'amenity' → amenities.amenity_name" so the search doesn't waste time checking transaction histories.

### The Tool: `filter_properties`

**What it does:**
Instead of having one tool to search by location, another to search by city, and a third to search by project name—this single function accepts *everything* at once. It dynamically filters multiple database tables (`transactions`, `projects`, `listings`, and `amenities`) based entirely on whatever lists of keywords you give it.

**Simple Explanation:**
Think of it like an advanced Amazon item filter sidebar. You can tick multiple boxes for "City," multiple boxes for "Location," and multiple for "Property Type"—and it applies them all simultaneously across all your datasets inside PostgreSQL.

**Example Scenario:**

- **User Query:** *"Baner and Kiwale of Pune for flat"*
- **What the AI Extracts:**
  - `locations` = `["Baner", "Kiwale"]`
  - `cities` = `["Pune"]`
  - `property_types` = `["flat"]`
- **What the Tool Does:**
  It takes the preferred tables and applies these rules. For the `projects` table, it looks for records where the city is 'Pune', the property type is 'flat', AND the location contains either 'Baner' OR 'Kiwale'.
