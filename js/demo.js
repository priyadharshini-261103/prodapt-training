console.log("hellow there");
b="abc"
console.log(typeof(b));
a=123765348756348756348756348
console.log(BigInt(a))
 
c=10
d=1234764287652945246758248274356
// console.log(c + BigInt(d))    will get an error here because we cant mix number and bigint
console.log(c + d) //no error here
 
e="10"
console.log(e+c)  //concatenated string and number
console.log(typeof(e+c))  //string datatype
 
 
n1=null
console.log(typeof(n1)) //object data type. it is a long standing bug of js
 
console.log(NaN == NaN) //false
 
// NaN is not a number, null is not an object
 
console.log([] + []) //empty string
 
console.log([] + {}) //bug of js, [object scope, block scope]
console.log({} + []) //same output as above
 
console.log(true + true)
 
console.log("5" - 2) //output is 3. (+ converts into string) (- converts into number)
 
console.log(!"false") //false is getting as output. taking the exactvalue
console.log(!!"false") //true is the output
 
console.log(Boolean("false")) //if it contains a value then it gives true
console.log(Boolean("")) //snice no value so we get false here
console.log(Boolean(" ")) //there is a space so we get true
 
console.log(Boolean([])) //again true
console.log(Boolean(null)) //false
 
console.log(Boolean(NaN)) //false
console.log(null == undefined) //true  (== is loosely equal)
console.log(null === undefined) //false here as === is strint evaluaiton
 
console.log("2" + 1 + 1)//otuput is 211
console.log(1 + 1 + "2") //output is 22
 
// undefined is not occupying any memory
 
console.log(0 == "") //true
console.log(0 === "") //false

a=1,2,3,4
console.log(a) //1

let arr=Array.from("1234")
console.log(arr)