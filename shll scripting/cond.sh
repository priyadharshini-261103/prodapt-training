read -p "enter the age:" age 
if [ $age -gt 18 ]
then 
    echo "above 18"
elif [ $age -eq 18 ]
then
    echo "exactly 18"
else
    echo "below 18"
fi