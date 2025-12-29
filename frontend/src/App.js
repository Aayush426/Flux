import { useState } from "react";
import "@/App.css";
import Dashboard from "@/components/Dashboard";
import { Toaster } from "@/components/ui/sonner";

function App() {
  return (
    <div className="App">
      <Dashboard />
      <Toaster />
    </div>
  );
}

export default App;
