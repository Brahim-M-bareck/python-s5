import "./features/challenges_floors/game.css";

import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./features/challenges_floors/App";

createRoot(document.getElementById("root")!).render(
  <StrictMode><App /></StrictMode>,
);
