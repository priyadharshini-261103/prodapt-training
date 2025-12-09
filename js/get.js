async function getpost()
{
    try{
        const response = await fetch('https://jasonplaceholder.typicode.com/posts');
        const data=await response.json()
        console.log("async data: ",data)
    }
    catch(error)
    {
        console.log(error)
    }
}
getpost()