read -p "Enter directory path: " dir
if [ -d "$dir" ]
then
    if [ -w "$dir" ]
    then 
    echo "Directory exist and writable"
    else
    echo "Directory exist and not writable"
    fi
else
    echo "Directory doesnt exist"
fi
