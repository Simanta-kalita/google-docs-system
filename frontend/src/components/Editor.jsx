// src/components/Editor.jsx
import React, { useEffect, useRef, useMemo } from "react";
import { useYjsSync } from "../hooks/useYjsSync";
import { QuillBinding } from "y-quill";
import Quill from "quill";
import "quill/dist/quill.snow.css";
import QuillCursors from "quill-cursors";

Quill.register("modules/cursors", QuillCursors);

const CURSOR_COLORS = [
  "#ff8a65",
  "#4fc3f7",
  "#81c784",
  "#ffd54f",
  "#ba68c8",
  "#f06292",
];
const ANIMAL_NAMES = [
  "Giraffe",
  "Elephant",
  "Penguin",
  "Koala",
  "Tiger",
  "Panda",
  "Kangaroo",
];

const Editor = ({ documentId, inputVal, setInputVal, handleJoin }) => {
  const editorRef = useRef(null);
  const quillInstance = useRef(null);
  const bindingRef = useRef(null);
  const wsUrl = import.meta.env.VITE_WS_URL || "ws://localhost:8000/ws";

  const { ydoc, provider, synced } = useYjsSync(documentId, wsUrl);

  const currentUser = useMemo(() => {
    const randomColor =
      CURSOR_COLORS[Math.floor(Math.random() * CURSOR_COLORS.length)];
    const randomName =
      "Anonymous " +
      ANIMAL_NAMES[Math.floor(Math.random() * ANIMAL_NAMES.length)];
    return { name: randomName, color: randomColor };
  }, []);

  useEffect(() => {
    if (editorRef.current && !quillInstance.current) {
      quillInstance.current = new Quill(editorRef.current, {
        theme: "snow",
        modules: {
          cursors: { transformOnTextChange: true },
        },
        placeholder: "Start typing...",
      });
    }
  }, []);

  useEffect(() => {
    if (!quillInstance.current || !ydoc || !provider || !provider.awareness) {
      return;
    }

    const ytext = ydoc.getText("quill");

    provider.awareness.setLocalStateField("user", {
      name: currentUser.name,
      color: currentUser.color,
    });

    bindingRef.current = new QuillBinding(
      ytext,
      quillInstance.current,
      provider.awareness,
    );

    return () => {
      if (bindingRef.current) {
        bindingRef.current.destroy();
        bindingRef.current = null;
      }
    };
  }, [ydoc, provider, currentUser]);

  return (
    <>
      {/* 1. The Fixed App Shell / Navbar */}
      <header className="navbar">
        <div className="nav-left">
          <span className="logo">📝</span>
          <span className="app-title">Simanta Docs</span>
        </div>

        <form onSubmit={handleJoin} className="nav-center">
          <input
            type="text"
            className="room-input"
            value={inputVal}
            onChange={(e) => setInputVal(e.target.value)}
            placeholder="Room ID"
          />
          <button type="submit" className="join-btn">
            Join
          </button>
        </form>

        <div className="nav-right">
          <div className="sync-status">
            <span className={`status-dot ${synced ? "live" : ""}`}></span>
            {synced ? "Saved" : "Connecting..."}
          </div>
          <div className="user-badge">
            <div
              className="user-avatar"
              style={{ backgroundColor: currentUser.color }}
            >
              {currentUser.name.charAt(10)}{" "}
              {/* Gets the first letter of the animal name */}
            </div>
            {currentUser.name}
          </div>
        </div>
      </header>

      {/* 2. The Workspace (Gray canvas + White Paper) */}
      <main className="workspace">
        <div className="document-scroll-container">
          <div ref={editorRef} />
        </div>
      </main>
    </>
  );
};

export default Editor;
