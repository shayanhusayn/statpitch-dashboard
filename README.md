# StatPitch Analytics Dashboard

**[🎬 Watch the 3-Minute Video Demo Here](https://www.youtube.com/watch?v=OkpMyu5RnSE)**

## Overview
StatPitch is a web application designed to track and visualize football league data. It features an ETL data pipeline, a normalized MySQL database, and a responsive frontend dashboard. 

## System Architecture

### 1. Data Ingestion (ETL Pipeline)
The backend utilizes a Python-based ETL (Extract, Transform, Load) script (`insert.py`) to process raw JSON data. The script parses deeply nested API responses for 6 major leagues(`response.py`), transforming the data into relational formats, and safely loading it into the local MySQL database using Stored Procedures and `INSERT IGNORE` to maintain idempotency.

### 2. Frontend Presentation (Flask)
The presentation layer is built with **Python Flask** and styled using **Tailwind CSS**. It utilizes Jinja2 templating to dynamically render database queries into a dark-themed, responsive dashboard. The routing leverages dynamic URL parameters (e.g., `?league=2021`) to filter data contextually without requiring redundant HTML templates.

---

## Database Design & Architecture

The core of the application is a normalized relational database designed to handle complex sports analytics.

### Relational Schema
The physical schema below demonstrates the implementation of Primary Keys (PK) and Foreign Keys (FK) to enforce referential integrity across the application.

![Relational Schema](schema.jpeg)

### Schema Relationships
The database enforces strict relationships to ensure data consistency:
* **Leagues to Matches (1:N):** A single league contains multiple matches. The `Matches` table references `league_id` (FK).
* **Clubs to Matches (1:N & 1:N):** The `Matches` table contains two foreign keys linking to the `Clubs` table (`home_club_id` and `away_club_id`), establishing who is playing and hosting.
* **Clubs to Players (1:N):** A club employs multiple players. The `Players` table references the `club_id` (FK).
* **Clubs to Coaches (1:N):** A club employs managerial staff. The `Coaches` table references the `club_id` (FK).

---

## SQL Views for Optimization

To adhere to the DRY (Don't Repeat Yourself) principle and maintain a thin application layer, complex aggregations and repetitive joins were abstracted into **SQL Views** at the database level:

1. **`LeagueStandings` View:** Instead of calculating points, goal differences, and match statuses within Python, this view runs a complex aggregation utilizing `SUM(CASE WHEN...)` logic. The Flask app simply queries this view, drastically improving code readability and performance.
   
2. **`MatchDetailsView` View:** Fetching match data requires joining the `Matches` table to the `Clubs` table twice (once for the home team, once for the away team) to retrieve crests and names. This view pre-compiles those joins, allowing the Python routing to treat complex relational match data as a single, flat table.

---

## How to Run Locally

1. **Install Dependencies:** Run `pip install -r requirements.txt` to install Flask and MySQL connector packages.
2. **Start the Database:** Ensure your local MySQL instance is running and the database schema is imported.
3. **Run the ETL:** Run `python scripts/insert.py` to populate the database with the JSON data.
4. **Start the Server:** Run `flask run`.
5. **Access the App** 