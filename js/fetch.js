fetch('https://jasonplaceholder.typicode.com/posts')
.then(response => response.json())
.then(data => {
    console.log("fetched data : ",data)
})
.catch(error =>{
    console.log("error",error)
})