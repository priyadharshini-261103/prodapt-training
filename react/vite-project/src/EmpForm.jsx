import React,{useState} from "react";
function ControlledEx(){
    const[name,setName]=useState("");
    const handleChange = (e) => {
        setName(e.target.value);
    }
    const handleSubmit = (e) => {
        e.preventDefault();
        alert("Hello, "+name);
    };
    return(
        <form onSubmit={handleSubmit}>
            <input type="text" value={name} onChange={handleChange} />
            
        </form>
    );
}
export default ControlledEx;