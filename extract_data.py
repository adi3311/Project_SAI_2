import json
import os
from dotenv import load_dotenv
from llama_index.core import SimpleDirectoryReader
from llama_index.core.llms import ChatMessage
from llama_index.llms.cohere import Cohere

load_dotenv()

llm = Cohere(
    api_key=os.getenv("COHERE_API_KEY"),
    model="command-r-plus-08-2024",
)

# 1. טעינת כל קבצי ה-md מהתיקייה
documents = SimpleDirectoryReader(input_dir="kiro-steering").load_data()
print(f"נטענו {len(documents)} קבצים.")

all_items = {
    "decisions": [],
    "rules": [],
    "warnings": [],
}

# 2. מעבר על כל קובץ וחילוץ פריטים מובנים
for doc in documents:
    file_name = doc.metadata.get("file_name", "unknown")
    prompt = f"""
Analyze the following markdown documentation from file '{file_name}'.
Extract ALL technical decisions, architectural choices, rules/guidelines, and warnings/constraints.
Return ONLY valid raw JSON matching this exact structure (no markdown, no backticks, no explanations):
{{
  "decisions": [{{"title": "...", "summary": "...", "source_file": "{file_name}"}}],
  "rules": [{{"rule": "...", "scope": "...", "source_file": "{file_name}"}}],
  "warnings": [{{"area": "...", "message": "...", "severity": "high", "source_file": "{file_name}"}}]
}}

Document:
{doc.text}
"""
    response = llm.chat([ChatMessage(role="user", content=prompt)])
    raw = response.message.content.strip()
    print(f"--- RAW FROM {file_name} ---")
    print(raw[:300])  # נדפיס את ההתחלה כדי לראות מה המודל החזיר

    # ניקוי סימני ```json אם המודל הוסיף
    if raw.startswith("```"):
        raw = raw.strip("`").removeprefix("json").strip()

    try:
        parsed = json.loads(raw)
        all_items["decisions"].extend(parsed.get("decisions", []))
        all_items["rules"].extend(parsed.get("rules", []))
        all_items["warnings"].extend(parsed.get("warnings", []))
        print(f"חולץ בהצלחה מ: {file_name}")
    except json.JSONDecodeError:
        print(f"שגיאה בפענוח JSON עבור: {file_name}")
# 3. שמירה לקובץ JSON
output = {
    "schema_version": "1.0",
    "items": all_items,
}

with open("extracted_data.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print("נשמר בהצלחה לקובץ extracted_data.json!")