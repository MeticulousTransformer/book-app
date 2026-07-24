import { Navigate, createBrowserRouter } from "react-router-dom";
import { AppShell } from "../components/layout/AppShell";
import { BookDashboardPage } from "../pages/BookDashboardPage";
import { EntityDetailPage } from "../pages/EntityDetailPage";
import { EntryEditorPage } from "../pages/EntryEditorPage";
import { GalleryPage } from "../pages/GalleryPage";
import { HomePage } from "../pages/HomePage";
import { SearchPage } from "../pages/SearchPage";
import { SectionExplorerPage } from "../pages/SectionExplorerPage";
import { WorldDashboardPage } from "../pages/WorldDashboardPage";

export const router = createBrowserRouter([
  {
    path: "/",
    element: <AppShell />,
    children: [
      { index: true, element: <HomePage /> },
      { path: "worlds/:worldId", element: <WorldDashboardPage /> },
      { path: "worlds/:worldId/books/:bookId", element: <BookDashboardPage /> },
      { path: "worlds/:worldId/entities/:entityType/:entityId", element: <EntityDetailPage /> },
      { path: "worlds/:worldId/books/:bookId/sections", element: <SectionExplorerPage /> },
      { path: "entries/:entryId/edit", element: <EntryEditorPage /> },
      { path: "worlds/:worldId/gallery", element: <GalleryPage /> },
      { path: "search", element: <SearchPage /> },
      { path: "*", element: <Navigate to="/" replace /> },
    ],
  },
]);
