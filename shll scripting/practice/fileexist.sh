read -p "Enter file name: " filename
if [ -e $filename ]
then
    cat $filename
else
    echo "File doesnt exist"
fi