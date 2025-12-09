read -p "Enter a number : " num1
read -p "Enter another number : " num2
read -p "Enter the operator : " op
case "$op" in 
    +) 
        res=$(expr $num1 + $num2) ;;
    -) 
        res=$(expr $num1 - $num2) ;;
    /) 
        res=$(expr $num1 / $num2) ;;
    \*) 
        res=$(expr $num1 \* $num2) ;;
    %) 
        res=$(expr $num1 % $num2) ;;
    *) 
        echo "Invalid operator"
        exit 1 ;;
esac

echo "result : $res"
