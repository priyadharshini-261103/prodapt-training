read filename
#filename="${filename}.sh"
lines=$(wc -l < "$filename")
echo $(("$lines"+1))