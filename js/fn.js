// function f1(){
//     console.log("hi...")
// }
// f1();
// //fn expression
// const ans=function()
// {
//     console.log("hello...")
// }
// ans();
// // arrow mark fn
// // types -> no param, single param, multiple param, multiline param
// const demo = () => 
// {
//     console.log("welcome to arrow mark fn ")
// }
// demo()
// // one param
// const sqr = x => x*x
// console.log(sqr(9))
// // multiple param
// const add = (x,y) => x+y
// console.log(add(2,3))
// //multiline param
// const demo1 = (a,b) => 
// {
//     var ans=a+b
//     console.log("welcome to multi line arrow mark fn ",ans)
// }
// console.log(demo1(8,8))
// demo1(8,8)

// // usage of this arrow fn 
// const s1=[1,2,3,4,5]
// const sqr1=s1.map(n => n*n)
// console.log(sqr1)
// console.log(s1)

// // anonymous fn 
// setTimeout(function()
// {
//     console.log("srry fo delay")
// },2000);

// // immediate invoke fn
// (
//     function()
//     {
//         console.log("i will be calling immediately")
//     }
// )();

// // constructor
// function Person(name)
// {
//     this.name=name
// }
// const p1=new Person("priya")

// iterator or generator fn
function* greet()
{
    yield "hi";
    yield "hi welcome";
    yield "hello";
    yield "good day";

}
const g1=greet()
console.log(g1.next())
console.log(g1.next())
console.log(g1.next())
console.log(g1.next())
console.log(g1.next())

//infinite iterator
function* cnt()
{
    let i=0;
    while(true){
        yield i++
    }
}
const c=cnt()
console.log(c.next())

// arguments not specified fn 
function f1()
{
    console.log(arguments[0],arguments[1])
}
f1("a","b")


function f2(...num)
{
    return num.reduce((a,b)=>a+b)
}
console.log(f2(1,2,3,4,5,6,7))
//callback
function g2(name,call)
{
    console.log(name)
    call()
}
function g3()
{
    console.log("fn is called")
}
g2("karthika",g3)