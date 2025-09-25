import { useState, useEffect } from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import { LeftSidebar } from "./components/LeftSidebar";
import { RightSidebar } from "./components/RightSidebar";
import { MainContent } from "./components/MainContent";
import { HistoryDashboard } from "./components/HistoryDashboard";
import Dashboard from "./pages/Dashboard";
import DocumentUpload from "./pages/DocumentUpload";
import SwiftRResults from "./pages/SwiftRResults";
import SwiftCResults from "./pages/SwiftCResults";
import SwiftGResults from "./pages/SwiftGResults";
import SearchResults from "./pages/SearchResults";
import UserProfile from "./pages/UserProfile";

export default function App() {
  const [selectedRecordId, setSelectedRecordId] = useState<string | null>(null);
  const [leftSidebarCollapsed, setLeftSidebarCollapsed] = useState(false);
  const [rightSidebarCollapsed, setRightSidebarCollapsed] = useState(false);
  const [isDarkMode, setIsDarkMode] = useState(() => {
    // Check for saved theme preference or default to light
    if (typeof window !== "undefined") {
      return (
        localStorage.getItem("theme") === "dark" ||
        (!localStorage.getItem("theme") &&
          window.matchMedia("(prefers-color-scheme: dark)").matches)
      );
    }
    return false;
  });

  useEffect(() => {
    // Apply dark class to document element
    if (isDarkMode) {
      document.documentElement.classList.add("dark");
      localStorage.setItem("theme", "dark");
    } else {
      document.documentElement.classList.remove("dark");
      localStorage.setItem("theme", "light");
    }
  }, [isDarkMode]);

  const handleSelectRecord = (recordId: string) => {
    setSelectedRecordId(recordId);
    // Additional logic to load the record data into the chat interface
    console.log("Selected record:", recordId);
  };

  return (
    <div className="h-screen w-screen flex bg-background">
      {/* Left Navigation Column */}
      <LeftSidebar
        isCollapsed={leftSidebarCollapsed}
        onToggle={() => setLeftSidebarCollapsed(!leftSidebarCollapsed)}
        isDarkMode={isDarkMode}
        onToggleDarkMode={() => setIsDarkMode(!isDarkMode)}
      />

      {/* Main Content Area */}
      <div className="flex-1 overflow-auto">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/upload" element={<DocumentUpload />} />
          <Route path="/swift-r/:id?" element={<SwiftRResults />} />
          <Route path="/swift-c/:id?" element={<SwiftCResults />} />
          <Route path="/swift-g/:id?" element={<SwiftGResults />} />
          <Route path="/search" element={<SearchResults />} />
          <Route
            path="/history"
            element={<HistoryDashboard onSelectRecord={handleSelectRecord} />}
          />
          <Route path="/profile" element={<UserProfile />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </div>

      {/* Right Navigation Column */}
      <RightSidebar
        isCollapsed={rightSidebarCollapsed}
        onToggle={() => setRightSidebarCollapsed(!rightSidebarCollapsed)}
      />
    </div>
  );
}
