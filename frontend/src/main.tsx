import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";

// index.html의 <div id="root"> 안에 App 컴포넌트를 그린다
createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
