user="admin"
password="123"
read -p "Enter username: " input_user
read -p "Enter password: " input_passwd
if [ $user == $input_user ] && [ $password == $input_passwd ]
then
    echo "Login successful"
else
    echo "Access denied"
fi