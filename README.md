
# 🏎️ Formula 1 Text-to-SQL using Large Language Models

A Natural Language to SQL application that enables users to query a Formula 1 SQLite database using plain English.

Instead of sending the entire database schema to the language model, the system first identifies the most relevant database tables using semantic similarity. It then builds a dynamic schema, generates valid SQLite SQL using **Gemma 3**, validates the generated query, executes it against the database, and displays the results through an interactive Streamlit interface.

---

# 📸 Demo

> Add screenshots or GIFs here.

---

# 🚀 Features

- Natural Language → SQL
- Semantic table retrieval using Sentence Transformers
- Dynamic schema generation
- Prompt engineering for SQL generation
- SQLite query generation using Gemma 3
- Automatic SQL cleaning and validation
- Safe SQL execution
- Relationship-aware schema construction
- Interactive Streamlit interface
- Modular project architecture

---

# 🏗️ System Architecture

```text
                User Question
                      │
                      ▼
         Semantic Table Retrieval
                      │
                      ▼
             Relevant Tables
                      │
                      ▼
         Dynamic Schema Builder
                      │
                      ▼
          Prompt Construction
                      │
                      ▼
             Gemma 3 (LLM)
                      │
                      ▼
         SQL Cleaning & Validation
                      │
                      ▼
             SQLite Execution
                      │
                      ▼
                   Results
```

---

# 📂 Project Structure

```text
chat_with_data/
│
├── app.py                     # Streamlit application
├── db.py                      # Dynamic schema generation
├── llm.py                     # SQL generation
├── embedding_search.py        # Semantic table retrieval
├── table_catalog.py           # Table metadata
│
├── formula_1.sqlite
├── database_description/
│
└── requirements.txt
```

---

# ⚙️ Technologies

- Python
- Streamlit
- SQLite
- Ollama
- Gemma 3
- Sentence Transformers
- Scikit-learn
- Pandas
- NumPy

---

# 🔍 How It Works

## 1. User Question

The user asks a question in natural language.

Example:

```text
Who won Monaco Grand Prix?
```

---

## 2. Semantic Table Retrieval

The question is converted into an embedding using

```text
sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

The system combines:

- Sentence embeddings
- Cosine similarity
- Keyword matching

to identify the most relevant database tables.

---

## 3. Dynamic Schema Generation

Instead of sending the complete database schema to the LLM, only the retrieved tables are converted into a schema.

The generated schema contains:

- Table names
- Column names
- Column descriptions
- Data types
- Relationships
- SQL generation rules

This significantly reduces prompt size while improving SQL quality.

---

## 4. Prompt Construction

A structured prompt is created containing:

- User question
- Retrieved schema
- Table relationships
- SQLite syntax rules
- SQL generation constraints
- Few-shot SQL examples
- Validation instructions

This guides the language model toward producing accurate SQLite queries.

---

## 5. SQL Generation

The prompt is sent to **Gemma 3** running locally through **Ollama**.

The model generates a single valid SQLite query.

---

## 6. SQL Cleaning & Validation

Before execution, every generated query is automatically processed.

The validation pipeline:

- Removes Markdown formatting
- Removes extra SQL statements
- Converts `TOP` → `LIMIT`
- Replaces unsupported SQLite functions
- Fixes common alias issues
- Validates SQL syntax
- Blocks dangerous SQL statements

Forbidden statements include:

- DROP
- DELETE
- UPDATE
- INSERT
- ALTER
- CREATE
- TRUNCATE
- REPLACE

---

## 7. Query Execution

The validated SQL query is executed against the Formula 1 SQLite database.

The results are displayed directly inside the Streamlit application.

---

# 🧠 Semantic Table Retrieval

Instead of searching the entire database, only the relevant tables are selected.

Example

Question

```text
Who drives for Ferrari?
```

Retrieved Tables

```text
results
drivers
constructors
races
```

---

Question

```text
Fastest lap in Bahrain
```

Retrieved Tables

```text
lapTimes
results
drivers
races
```

Automatic relationship expansion ensures that any required intermediate tables are also included before SQL generation.

---

# 💻 Example

Question

```text
Show race names with circuit names
```

Generated SQL

```sql
SELECT
    r.name AS race_name,
    c.name AS circuit_name
FROM races r
JOIN circuits c
ON r.circuitId = c.circuitId;
```

---

# 📦 Main Components

| Module | Description |
|---------|-------------|
| app.py | Streamlit user interface |
| db.py | Dynamic schema generation |
| embedding_search.py | Semantic table retrieval |
| llm.py | SQL generation using Gemma 3 |
| table_catalog.py | Table descriptions and keywords |
| formula_1.sqlite | Formula 1 relational database |

---

# 🔮 Future Improvements

- Database documentation retrieval
- SQL self-correction loop
- SQL execution feedback
- Query explanation mode
- Multi-turn conversations
- Support for PostgreSQL
- Support for MySQL
- Support for multiple databases
- Query caching
- Interactive data visualizations

---

# ▶️ Installation

```bash
git clone https://github.com/your_username/chat_with_data.git

cd chat_with_data

pip install -r requirements.txt

streamlit run app.py
```

---

# 📋 Requirements

```text
streamlit
pandas
numpy
scikit-learn
sentence-transformers
ollama
sqlite3
```

---

# ⭐ Key Highlights

- Large Language Models (LLMs)
- Natural Language to SQL
- Semantic Schema Retrieval
- Dynamic Schema Generation
- Prompt Engineering
- SQL Validation
- Safe Query Execution
- Streamlit Application
- SQLite Database
- Modular Architecture

---

# 👨‍💻 Author

**Karim Kesba**

Faculty of Computers and Artificial Intelligence

Artificial Intelligence Department