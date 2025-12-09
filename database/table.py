import mysql.connector
con=mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    port="3306",
    database="demo"

)
cursor=con.cursor()
cursor.execute("create table stud(id int,name text)")
print("done")
cursor.close()
con.close()