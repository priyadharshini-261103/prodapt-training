read -p "Enter the mark: " mark
if [ $mark -ge 90 ] && [ $mark -le 100 ]
then
    echo "A"
elif [ $mark -ge 75 ] && [ $mark -lt 90 ]
then
    echo "B"
elif [ $mark -ge 60 ] && [ $mark -lt 75 ]
then
    echo "C"
elif [ $mark -lt 60 ]
then
    echo "Fail"
else
    echo "Enter valid mark input"
fi