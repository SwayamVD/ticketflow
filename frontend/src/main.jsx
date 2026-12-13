import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { Toaster } from "react-hot-toast";
import App from "./App.jsx";
import "./index.css";

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <BrowserRouter>
      <App />
      <Toaster
        position="top-right"
        toastOptions={{
          duration: 4000,
          style: {
            background: "#1a1a20",
            color: "#f0f0f4",
            border: "1px solid #2a2a35",
            fontFamily: "DM Sans, sans-serif",
            fontSize: "13px",
          },
        }}
      />
    </BrowserRouter>
  </React.StrictMode>,
);
