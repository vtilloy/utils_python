#!/usr/bin/env python3 

# from https://gitlab.com/vtilloy/utils_python 
# Purpose of the script: explore database.db 

import sqlite3

conn = sqlite3.connect('database.db')
cur = conn.cursor()

#cur.execute("PRAGMA table_info(Sequence)")
#for column in cur.fetchall():
#    print(column)

#try:
#    cur.execute("SELECT glims FROM Sequence LIMIT 5")
#    print(cur.fetchall())
#except Exception as e:
#    print("Error:", e)

cur.execute("PRAGMA table_info(Sequence)")
print(cur.fetchall())

conn.close()