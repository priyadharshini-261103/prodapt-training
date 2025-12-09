class Person
{ // shpould have only one constructor
    constructor(name)
    {
        this.name=name
        console.log("para")

    }
    getdata()  //fn
    {
        return this.name
    }
    set name(newname)
    {
        this.name=name
    }
}
const p1=new Person();
p1.name="priya"
console.log()