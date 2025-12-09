IFS="-" read -p "Enter the date: " date month 
if [ $date -lt 32 ] && [ $date -gt 0 ] && [ $month -lt 13 ] && [ $month -gt 0 ]
then
    if [ $month -eq 1 ] || [ $month -eq 3 ] || [ $month -eq 5 ] || [ $month -eq 7 ] || [ $month -eq 8 ] || [ $month -eq 10 ] || [ $month -eq 12 ] && [ $date -lt 32 ]
    then
        echo "Valid date"
    elif [ $month -eq 4 ] || [ $month -eq 6 ] || [ $month -eq 9 ] || [ $month -eq 11 ] && [ $date -lt 31 ]
    then
        echo "Valid date"
    elif [ $month -eq 2 ] && [ $date -lt 29 ]
    then
        echo "Valid date"
    else 
        echo "Not a valid date"
    fi
else
    echo "Not a valid date"
fi
