import { useState } from "react";

export default function Counter(){
    // let count = 0;
    const [count,setCount]=useState(0);

    function handleClick(){
        setCount(count+1);
    }

    return <button onClick={handleClick}>  {count} </button>
}