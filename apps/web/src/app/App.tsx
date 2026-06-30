import { Navigate, Route, Routes } from "react-router-dom";
import { Layout } from "../components/Layout";
import { ChatPage } from "../pages/ChatPage";
import { DashboardPage } from "../pages/DashboardPage";
import {
  AgentActivityPage,
  ArchitecturePage,
  CodeExplorerPage,
  CodeReviewPage,
  DependencyGraphPage,
  DocumentationPage,
  LogsPage,
  MemoryPage,
  PullRequestsPage,
  UMLPage,
} from "../pages/GenericPages";
import { ModelManagerPage } from "../pages/ModelManagerPage";
import { RepositoryPage } from "../pages/RepositoryPage";
import { SearchPage } from "../pages/SearchPage";
import { SettingsPage } from "../pages/SettingsPage";
import { TerminalPage } from "../pages/TerminalPage";

export function App() {
  return (
    <Routes>
      <Route element={<Layout />} path="/">
        <Route element={<DashboardPage />} index />
        <Route element={<ChatPage />} path="chat" />
        <Route element={<RepositoryPage />} path="repos" />
        <Route element={<CodeExplorerPage />} path="explorer" />
        <Route element={<SearchPage />} path="search" />
        <Route element={<ArchitecturePage />} path="architecture" />
        <Route element={<UMLPage />} path="uml" />
        <Route element={<DependencyGraphPage />} path="deps" />
        <Route element={<PullRequestsPage />} path="prs" />
        <Route element={<CodeReviewPage />} path="review" />
        <Route element={<DocumentationPage />} path="docs" />
        <Route element={<TerminalPage />} path="terminal" />
        <Route element={<AgentActivityPage />} path="activity" />
        <Route element={<MemoryPage />} path="memory" />
        <Route element={<SettingsPage />} path="settings" />
        <Route element={<ModelManagerPage />} path="models" />
        <Route element={<LogsPage />} path="logs" />
        <Route element={<Navigate replace to="/" />} path="*" />
      </Route>
    </Routes>
  );
}
