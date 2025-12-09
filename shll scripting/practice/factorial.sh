fact(){
    ans=1
    n=$1
    while [ $n -gt 1 ]
    do
        ans=$(( ans * n))
        n=$((n - 1))
    done
    echo $ans

}
read -p "Enter a number :" num
fact $num