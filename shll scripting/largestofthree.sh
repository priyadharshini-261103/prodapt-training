read -p "Enter three numbers:" num1 num2 num3
if [ $num1 -ge $num2 ]
then
    if [ $num1 -ge $num3 ]
    then
        echo "The greatest number is : $num1"
    
    else
        echo "The greatest number is : $num3"
    fi
elif [ $num2 -ge $num3 ]
then
    echo "The greatest number is : $num2"
else
    echo "The greatest number is : $num3"
fi