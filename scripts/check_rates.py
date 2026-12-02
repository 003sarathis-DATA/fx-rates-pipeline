import sys
import psycopg2

conn = psycopg2.connect(host="rates-db", dbname="rates", user="postgres", password="postgres")
cur = conn.cursor()

cur.execute("SELECT COUNT(*) FROM weekly_rates")
total = cur.fetchone()[0]

cur.execute("SELECT COUNT(*) FROM weekly_rates WHERE avg_rate IS NULL OR avg_rate <= 0")
bad = cur.fetchone()[0]

cur.execute("""SELECT COUNT(*) FROM (
    SELECT week_start, currency FROM weekly_rates
    GROUP BY week_start, currency HAVING COUNT(*) > 1) d""")
dups = cur.fetchone()[0]

print("rows:", total, "| bad rates:", bad, "| duplicates:", dups)

if total == 0 or bad > 0 or dups > 0:
    print("DATA CHECK FAILED")
    sys.exit(1)

print("DATA CHECK PASSED")
conn.close()