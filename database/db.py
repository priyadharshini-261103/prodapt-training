import mysql.connector
con=mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    port="3306"

)
cursor=con.cursor()
cursor.execute("create database demo")
print("done")
cursor.close()
con.close()