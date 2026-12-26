# Project_SAI_2
RAG &amp; Event-Driven Router Workflow using LlamaIndex, Cohere, Pinecone, and Gradio with structured JSON extraction.
# Project_SAI_2

פרויקט של מערכת RAG עם Event-Driven Workflow ו-Router, שבניתי במסגרת הלימודים עם LlamaIndex, Cohere, Pinecone ו-Gradio.

המערכת עונה על שאלות מתוך קבצי התיעוד של הפרויקט (`product.md`, `structure.md`, `tech.md`), ומחליטה לבד לאיזה מסלול לשלוח כל שאלה:
- חיפוש רגיל ב-Pinecone (לשאלות כלליות)
- או קריאה מקובץ JSON שחולץ מראש (לשאלות של רשימות/סיכומים כמו החלטות טכניות, כללים ואזהרות).

## הקבצים בפרויקט
- `kiro-steering/` - קבצי ה-`.md` של הפרויקט (`product.md`, `structure.md`, `tech.md`).
- `prepare.py` - טוען את הקבצים, עושה embeddings עם Cohere ושומר ב-Pinecone.
- `extract_data.py` - עובר על כל הקבצים, מחלץ החלטות (`decisions`), כללים (`rules`) ואזהרות (`warnings`), ושומר ל-`extracted_data.json`.
- `extracted_data.json` - הנתונים המובנים שחולצו מהקבצים.
- `router_workflow.py` - הקוד הראשי שמריץ את ה-Workflow, ה-Router וממשק ה-Gradio.
- `flowchart.html` - תרשים זרימה של איך המערכת עובדת.

## איך להריץ
צריך קובץ `.env` עם המפתחות:
```env
COHERE_API_KEY=your_key_here
PINECONE_API_KEY=your_key_here
