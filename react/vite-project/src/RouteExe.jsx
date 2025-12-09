// import {BrowserRouter} from "react-router-dom";
// <BrowserRouter>
// <Routes> 
//       <Route>
//         <Link to="/about"></Link>
//         <NavLink></NavLink>
//         <Outlet></Outlet>
//       </Route>
// </Routes>


// </BrowserRouter>
// <useParam></useParam>


import React from "react";  
import { BrowserRouter, Routes, Route, Link, Navigate } from "react-router-dom";
 
function Home(){
return (
<div>
<h2>Home</h2>
<p>Welcome! This is the home page.</p>
</div>
);
}
function About() {
return (
<div>
<h2>About</h2>
<p>This simple example shows basic routing with react-router-dom v6.</p>
</div>
);
}
function Contact() {
return (
<div>
<h2>Contact</h2>
<p>Reach out at <strong>you@domain.com</strong> (example).</p>
</div>
);
}
function Main1(){
    return (
        <>
        <BrowserRouter>
       
        <div style={{ padding: 20 }}>
        <h1>Simple Routing Example</h1>
        {/* Navigation links */}
<nav style={{ marginBottom: 16 }}>
<Link to="/" style={{ marginRight: 12 }}>Home</Link>
<Link to="/about" style={{ marginRight: 12 }}>About</Link>
<Link to="/contact">Contact</Link>
</nav>
<Routes>
    <Route path="/" element={<Home />}/>
    <Route path="/about" element={<About />}/>
    <Route path="/contact" element={<Contact />}/>
    <Route path="*" element={<Navigate to="/" replace />} />
</Routes>
        </div>
        </BrowserRouter>
        </>
    )
}
export default Main1;