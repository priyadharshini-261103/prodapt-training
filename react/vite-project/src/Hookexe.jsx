import React,{useState,useEffect} from "react";
function Count(){
    const[count,setCount]=useState(0);
    useEffect(
        ()=>{
            document.title=`count is ${count}`;
        },[count]);

    return(
        <>
            <p>Count is {count}</p>
            <button onClick={()=>setCount(count+1)}>Increment</button>
        </>
    )
}
export default Count;