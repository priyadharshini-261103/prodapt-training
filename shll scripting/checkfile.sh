read -p "Enter file name : " file
if [ -f "$file" ]
then 
    if [ -s "$file" ]
    then
        echo "The file is not empty"
    else
        echo "The file is empty"
    fi
else
    echo "File doesnt exist"
fi