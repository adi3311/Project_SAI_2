# Project_SAI_2
RAG &amp; Event-Driven Router Workflow using LlamaIndex, Cohere, Pinecone, and Gradio with structured JSON extraction.
# Project_SAI_2

מערכת שאלות-תשובות חכמה (RAG) המבוססת על **Event-Driven Workflow** ו-**Router**, שבניתי עם **LlamaIndex**, **Cohere**, **Pinecone** ו-**Gradio**.

## מטרת הפרויקט
המערכת מאפשרת לשאול שאלות בשפה חופשית על קבצי התיעוד של הפרויקט (`product.md`, `structure.md`, `tech.md`).
לכל שאלה שמגיעה מהמשתמש, ה-Router מזהה את סוג השאלה ומחליט לבד לאיזה מסלול לשלוח אותה:
- **מסלול `rag` (חיפוש סמנטי ב-Pinecone)** – לשאלות כלליות והסברים על הפרויקט.
- **מסלול `extract` (חילוץ מובנה מ-JSON)** – לשאלות של ריכוז, רשימות או סיכומים (`decisions`, `rules`, `warnings`) מתוך הקובץ `extracted_data.json`.

## הקבצים בפרויקט
- `kiro-steering/` – תיקיית קבצי ה-`.md` של הפרויקט (`product.md`, `structure.md`, `tech.md`).
- `prepare.py` – טוען את הקבצים, מחלק ל-chunks, יוצר embeddings עם Cohere ושומר באינדקס ב-Pinecone.
- `extract_data.py` – עובר על כל הקבצים, מחלץ החלטות (`decisions`), כללים (`rules`) ואזהרות (`warnings`), ושומר לקובץ `extracted_data.json`.
- `extracted_data.json` – קובץ הנתונים המובנה שחולץ מראש מהקבצים.
- `router_workflow.py` – הקוד הראשי שמריץ את ה-Workflow, ה-Router וממשק ה-Gradio.
- `flowchart.html` – תרשים זרימה שמראה איך המערכת עובדת.

## איך להריץ את הפרויקט
1. יוצרים קובץ `.env` בתיקייה הראשית של הפרויקט ומכניסים לתוכו את המפתחות:
```env
COHERE_API_KEY=your_cohere_api_key
PINECONE_API_KEY=your_pinecone_api_key
```
2. מריצים פעם אחת את הכנת האינדקס וחילוץ הנתונים:
```bash
uv run prepare.py
uv run extract_data.py
```
3. מריצים את השרת וממשק ה-Gradio:
```bash
uv run router_workflow.py
```
4. פותחים בדפדפן את הכתובת שמופיעה בטרמינל (`http://127.0.0.1:7860`) ושואלים שאלות.

## דוגמאות לשאלות שה-Agent יודע לענות
- **שאלות שנשלחות למסלול `rag` (חיפוש סמנטי ב-Pinecone):**
  - "באיזה מסד נתונים הפרויקט משתמש?"
  - "איך בנויה הארכיטקטורה של הצד-שרת והצד-לקוח?"
  - "מה המטרה העיקרית של המוצר?"
- **שאלות שנשלחות למסלול `extract` (חילוץ מובנה ב-JSON):**
  - "תביא לי רשימה מובנית ב-JSON של כל ההחלטות הטכניות והאזהרות בפרויקט"
  - "תציג את כל הכללים (`rules`) שחולצו מקבצי התיעוד"
  - "תן לי סיכום מובנה של כל ההחלטות (`decisions`) לפי קובץ מקור"
