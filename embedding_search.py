from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

from table_catalog import TABLE_CATALOG

model = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

# DESCRIPTION_PATH = r"D:/Downloads/minidev_0703/minidev/MINIDEV/dev_databases/formula_1/database_description"



documents = {}

for table, info in TABLE_CATALOG.items():

    text = f"""
Table Name:
{table}

Description:
{info["description"]}

Keywords:
{", ".join(info["keywords"])}

Important Columns:
{", ".join(info["important_columns"])}
"""

    documents[table] = text


table_names = list(documents.keys())

table_embeddings = model.encode(
    list(documents.values()),
    normalize_embeddings=True
)


def retrieve_tables(question, top_k=4):

    q_embedding = model.encode(
        question,
        normalize_embeddings=True
    )

    scores = cosine_similarity(
        [q_embedding],
        table_embeddings
    )[0]

    question_lower = question.lower()

    for i, table in enumerate(table_names):

       keywords = TABLE_CATALOG[table]["keywords"]

       for keyword in keywords:

         if keyword.lower() in question_lower:
            scores[i] += 0.30

    idx = np.argsort(scores)[::-1][:top_k]

    tables = [table_names[i] for i in idx]

    return expand_tables(tables)


def expand_tables(tables):

    tables = set(tables)

    if "results" in tables:
        tables.update(["drivers", "races", "constructors"])

    if "driverStandings" in tables:
        tables.update(["drivers", "races"])

    if "constructorStandings" in tables:
        tables.update(["constructors", "races"])

    if "qualifying" in tables:
        tables.update(["drivers", "constructors", "races"])

    if "lapTimes" in tables:
        tables.update(["drivers", "races"])

    if "pitStops" in tables:
        tables.update(["drivers", "races"])

    return list(tables)



