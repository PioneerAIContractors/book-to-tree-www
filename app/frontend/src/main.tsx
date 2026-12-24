import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import App from "./App";
import { CustomerSessionProvider } from "./session";
import "./styles/workbench.css";

createRoot(document.getElementById("app")!).render(
  <StrictMode>
    <BrowserRouter>
      <CustomerSessionProvider>
        <App />
      </CustomerSessionProvider>
    </BrowserRouter>
  </StrictMode>,
);
