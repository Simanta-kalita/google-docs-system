// src/App.jsx
import React, { useState } from "react";
import Editor from "./components/Editor";

function App() {
  const [docId, setDocId] = useState("demo-doc-123");
  const [inputVal, setInputVal] = useState("demo-doc-123");

  // Handle room joining logic
  const handleJoin = (e) => {
    e.preventDefault();
    if (inputVal.trim()) {
      setDocId(inputVal.trim());
    }
  };

  return (
    <div className="app-layout">
      {/* We pass the input state and join handler down to the Editor 
        so the Editor can render the Top Navigation Bar itself.
      */}
      <Editor
        key={docId}
        documentId={docId}
        inputVal={inputVal}
        setInputVal={setInputVal}
        handleJoin={handleJoin}
      />
    </div>
  );
}

export default App;
