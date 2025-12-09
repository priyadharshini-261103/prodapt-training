fetch('https://jasonplaceholder.typicode.com/posts',{
    method:'post',
    headers:
    {
        'content-type':'application/json'
    },
    body:JSON.stringify(
        {
            title:"new data",
            body:"this is the content",
            userId:1
        }
    )
}).then(response => response.json())
.then(data => { console.log("Posted the data",data)})
.catch(error =>{console.log("error",error)})