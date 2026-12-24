
import os
from pathlib import Path

from dotenv import load_dotenv
from databricks import sql


# Load environment variables
PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

def execute_sql(query, timeout_seconds=60):
    # Read connection details
    server_hostname = os.getenv("DATABRICKS_SERVER_HOSTNAME")
    http_path = os.getenv("DATABRICKS_HTTP_PATH")
    access_token = os.getenv("DATABRICKS_TOKEN")


    # Check whether credentials exist
    if not all([server_hostname, http_path, access_token]):
        raise ValueError("Missing Databricks connection details in .env")
    

    connection = None
    cursor = None
    try:
        # 3. Establish connection
        connection = sql.connect(
            server_hostname=server_hostname,
            http_path=http_path,
            access_token=access_token
        )
        # 4. Create cursor
        cursor = connection.cursor()

         # 5. Execute SQL
        cursor.execute(query)

         # 6. Fetch results
        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        return columns, rows

    except Exception as error:
        raise RuntimeError(
            f"Databricks SQL execution failed: {error}"
        ) from error


    finally:
         # 7. Close cursor
        if cursor is not None:
            cursor.close()

        # 8. Close connection
        if connection is not None:
            connection.close()  
