import psycopg2

def get_connection():
    return psycopg2.connect(
        dbname="geouniv",
        user="joaopinheiroc",
        password="",
        host="localhost"
    )
