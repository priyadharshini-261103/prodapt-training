let promise = new Promise(function(resolve,reject)
{
    let s1=true
    if(s1)
    {
        resolve("i have done with promise")
    }
    else{
        reject("sorry")
    }
}
);
promise.then(function(result)
{
    console.log(result)
})
.catch(function(error)
{
    console.log(error)
})
.finally(function()
{
    console.log("promise is done")
})
