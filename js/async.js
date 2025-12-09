function wait(){
    console.log("inside fn")
    return new Promise(resolve =>
    {
        setTimeout(()=>{resolve("waiting 3 sec...")},3000)
    }
    )
}
async function msg()
{
    console.log("waiting for msg");
    const msg1= await wait();
    console.log(msg1);
}
msg();