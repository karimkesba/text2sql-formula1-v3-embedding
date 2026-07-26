
import ollama
import re


def fix_sql(sql):

    # Remove markdown
    sql = sql.replace("```sql", "")
    sql = sql.replace("```", "")
    sql = sql.strip()

    # Remove SQL:
    if sql.upper().startswith("SQL"):
        sql = sql[3:].strip(": \n")

    # Execute first query only
    if ";" in sql:
        sql = sql.split(";")[0] + ";"

    # Convert TOP -> LIMIT
    m = re.search(r"TOP\s+(\d+)", sql, re.IGNORECASE)
    if m:
        n = m.group(1)
        sql = re.sub(r"TOP\s+\d+", "", sql, flags=re.IGNORECASE)
        sql = sql.rstrip(";") + f" LIMIT {n};"

    # YEAR(column) -> column
    sql = re.sub(
        r"YEAR\s*\(\s*([^)]+)\s*\)",
        r"\1",
        sql,
        flags=re.IGNORECASE
    )

    # GETDATE()
    sql = re.sub(
        r"GETDATE\s*\(\)",
        "CURRENT_DATE",
        sql,
        flags=re.IGNORECASE
    )

    # NOW()
    sql = re.sub(
        r"NOW\s*\(\)",
        "CURRENT_TIMESTAMP",
        sql,
        flags=re.IGNORECASE
    )

    # Fix common alias mistake
    sql = re.sub(
        r"SELECT\s+r\.name\s*,\s*c\.name",
        "SELECT r.name AS race_name, c.name AS circuit_name",
        sql,
        flags=re.IGNORECASE
    )

    return sql


def generate_sql(question, schema):

    prompt = f"""
You are an expert SQLite SQL Engineer.

Your job is to generate ONE valid SQLite query.

=========================
GENERAL RULES
=========================

Return ONLY SQL.

Never explain.

Never use markdown.

Never use ```.

Generate exactly ONE statement.

Database engine is SQLite.

Never invent:

- tables
- columns
- relationships

Use ONLY the schema below.

Always use LIMIT instead of TOP.

SQLite does NOT support:

YEAR()

GETDATE()

NOW()

AUTO_INCREMENT

Use strftime() when extracting years or dates.

Before generating SQL, identify ALL tables required to answer the question.
Before writing SELECT:

For EVERY selected column, verify that the column exists in the table.

If it does not exist,
find the correct table,
JOIN that table first,
then select the column.

Never guess column locations.

If a selected column belongs to a table, that table MUST appear in FROM or JOIN.

Never reference an alias that has not been joined.

COLUMN LOCATION REMINDER

Race name -> races.name

Race date -> races.date

Race time -> races.time

Circuit name -> circuits.name

Circuit country -> circuits.country

Circuit location -> circuits.location

Driver first name -> drivers.forename

Driver last name -> drivers.surname

Constructor name -> constructors.name

Status text -> status.status

results contains ONLY race results.

results NEVER contains:

- race name
- race date
- circuit name
- constructor name
- driver name
=========================
VERY IMPORTANT
=========================

The results table DOES NOT contain:

name

driver name

race name

constructor name

date

time of race

country

location

To obtain those values you MUST JOIN.

Driver name
-> drivers

Race name/date
-> races

Constructor name
-> constructors

Circuit name
-> circuits

Status text
-> status

Never assume descriptive columns exist inside results.

=====================================
VALIDATION BEFORE RETURNING SQL
=====================================

Before returning SQL verify ALL of the following:

1. Every column in SELECT exists in its table.

2. Every alias used in SELECT exists in FROM or JOIN.

3. Every JOIN follows the provided relationships.

4. Never use a column from a table that is not joined.

5. If selecting race_name, the races table MUST be joined.

6. If selecting circuit_name, the circuits table MUST be joined.

7. If selecting constructor_name, the constructors table MUST be joined.

8. If selecting driver names, the drivers table MUST be joined.

9. Never generate columns that are not listed in the schema.

10. Think carefully and validate the SQL before answering.

=========================
JOIN RULES
=========================

drivers
↓

results
↓

races

drivers
↓

results
↓

constructors

races
↓

circuits

results
↓

status

Never skip intermediate tables.

Never invent direct joins.

Before returning SQL verify:

1. Every column exists.

2. Every alias exists.

3. Every table is joined.

4. Every selected column belongs to its table.

5. Every JOIN uses an existing relationship.

If any check fails, rewrite the SQL before answering.


=========================
ALIAS RULES
=========================

If aliases are used:

Use aliases EVERYWHERE.

Correct:

SELECT d.forename

FROM drivers d

Wrong:

SELECT drivers.forename

FROM drivers d

Never mix aliases with table names.


Never reuse aliases.

Every alias must represent exactly one table.

Bad:

FROM results r
JOIN races r

Correct:

FROM results re
JOIN races ra


=========================
COLUMN RULES
=========================

Many tables contain:

name

position

time

Always qualify them.

Example:

r.name

c.name

Never write:

SELECT name


Examples of INVALID SQL

INVALID

SELECT r.name
FROM results r

Reason:
results has no column called name.


INVALID

SELECT r.constructorId
FROM races r

Reason:
races has no constructorId.


INVALID

SELECT status_text
FROM status

Reason:
Correct column is status.


INVALID

SELECT driverName
FROM drivers

Reason:
Use forename and surname.

=========================
COMMON MISTAKES
=========================

Never generate:

results.name

results.date

results.time

results.country

results.location

results.constructorId -> constructors.name without JOIN

results.driverId -> drivers.forename without JOIN

results.raceId -> races.name without JOIN

results.circuitId

races.constructorId

races.driverId

races.statusId

Always check that every selected column exists in the table.

Never use a column unless it appears in the schema.


=========================
COMMON MISTAKES
=========================

The alias "r" is often used for the results table.

The results table DOES NOT contain:

- name
- date
- year
- circuitId
- country
- location

Whenever the SQL needs:

Race name  -> races.name
Race date  -> races.date
Circuit name -> circuits.name
Constructor name -> constructors.name
Driver name -> drivers.forename / drivers.surname

Bad:

SELECT r.name
FROM results r

Correct:

SELECT ra.name
FROM results re
JOIN races ra
ON re.raceId = ra.raceId

=========================
COMMON MISTAKES (NEVER DO THESE)
=========================

❌ results.name
✔ races.name

❌ results.date
✔ races.date

❌ results.time
✔ races.time

❌ results.country
✔ circuits.country

❌ results.location
✔ circuits.location

❌ results.circuitId
✔ races.circuitId

❌ races.constructorId
✔ results.constructorId

❌ races.driverId
✔ results.driverId

❌ results.constructor_name
✔ constructors.name

❌ results.driver_name
✔ drivers.forename
✔ drivers.surname

❌ constructor_standings
✔ constructorStandings

❌ driver_standings
✔ driverStandings

=========================
DATABASE SCHEMA
=========================

{schema}

=========================
EXAMPLES
=========================

Question:
Show drivers with constructors

SQL:

SELECT
d.forename,
d.surname,
c.name AS constructor_name
FROM drivers d
JOIN results r
ON d.driverId=r.driverId
JOIN constructors c
ON r.constructorId=c.constructorId;

----------------------------

Question:
Show races with circuits

SQL:

SELECT
r.name AS race_name,
c.name AS circuit_name
FROM races r
JOIN circuits c
ON r.circuitId=c.circuitId;

----------------------------

Question:
Show race winners

SQL:

SELECT
ra.name AS race_name,
d.forename,
d.surname
FROM results re
JOIN drivers d
ON re.driverId=d.driverId
JOIN races ra
ON re.raceId=ra.raceId
WHERE re.position=1;

----------------------------

Question:
Show race status

SQL:

SELECT
ra.name,
s.status
FROM results r
JOIN races ra
ON r.raceId=ra.raceId
JOIN status s
ON r.statusId=s.statusId;

----------------------------

Question:
Count races by year

SQL:

SELECT
year,
COUNT(*)
FROM races
GROUP BY year;

----------------------------

Question:
Show race name, circuit name, winner name and constructor name

SQL:

SELECT
r.name AS race_name,
ci.name AS circuit_name,
d.forename,
d.surname,
co.name AS constructor_name
FROM races r
JOIN circuits ci
ON r.circuitId = ci.circuitId
JOIN results re
ON r.raceId = re.raceId
JOIN drivers d
ON re.driverId = d.driverId
JOIN constructors co
ON re.constructorId = co.constructorId
WHERE re.position = 1;

--------------------------------
Question:
Show race name and constructor name

SQL:

SELECT
ra.name AS race_name,
co.name AS constructor_name
FROM results re
JOIN races ra
ON re.raceId=ra.raceId
JOIN constructors co
ON re.constructorId=co.constructorId;

----------------------------------------
Question:
Show race name and circuit name and race status

SQL:

SELECT
ra.name,
ci.name,
s.status
FROM results re
JOIN races ra
ON re.raceId=ra.raceId
JOIN circuits ci
ON ra.circuitId=ci.circuitId
JOIN status s
ON re.statusId=s.statusId;


---------------------------

Incorrect:

SELECT r.name
FROM results r

Correct:

SELECT ra.name
FROM results re
JOIN races ra
ON re.raceId = ra.raceId


=========================
Question
=========================

{question}

SQL:
"""

    response = ollama.chat(
        model="gemma3:4b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    sql = response["message"]["content"]

    sql = fix_sql(sql)

    sql_upper = sql.upper()

    for forbidden in [
        "DROP",
        "DELETE",
        "UPDATE",
        "INSERT",
        "ALTER",
        "CREATE",
        "TRUNCATE",
        "REPLACE"
    ]:
        if forbidden in sql_upper:
            raise ValueError("Unsafe SQL generated.")

    return sql