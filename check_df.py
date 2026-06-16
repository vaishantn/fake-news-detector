import sqlite3
import pandas as pd


def check_df(sql_file_name, table_name, article_title):
    # Pass a WHERE clause directly to SQL
    query = f"SELECT * FROM {table_name} WHERE title = ?"

    try:
        with sqlite3.connect(sql_file_name) as c:
            # Pass the article title securely as a parameter argument
            matched_df = pd.read_sql_query(query, con=c, params=[article_title])

        if not matched_df.empty:
            print("remove article")
            return "remove_article"
        else:
            print("keep article")
            return "keep article"

    except (pd.errors.DatabaseError, sqlite3.OperationalError) as e:
        # Convert the error to a string to check its contents
        error_msg = str(e).lower()

        # If the table or database doesn't exist yet, treat it as empty
        if "no such table" in error_msg:
            print(
                f"⚠️ Notice: Table '{table_name}' does not exist yet. Treating database as empty."
            )
            return "keep article"
        else:
            # If it's a completely different database error, raise it
            raise e





