function file(call)
{
    console.log("downloading the file")
    setTimeout(()=> {
        console.log("completed")
        call();

    },3000
)
}
function pf()
{
    console.log("processong")

}
file(pf) // downloading the file   completed   processing
