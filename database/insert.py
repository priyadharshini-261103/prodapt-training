import mysql.connector
con=mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    port="3306",
    database="demo"

)
cursor=con.cursor()
sql ="insert into acc (id,name,balance) values (%s,%s,%s)"
values=[
    (1,"a",100.0),
    (2,"b",50.0)
]
cursor.executemany(sql,values)
columns=[desc[0] for desc in cursor.description]
cursor.execute("select * from acc")
for row in cursor.fetchall():
    print(row)
print("done")
cursor.close()
con.close()