import { Outlet, useParams } from "react-router-dom";
import { Sidebar } from "./Sidebar";
import { Topbar } from "./Topbar";

export function AppShell() {
  const { worldId, bookId } = useParams();

  return (
    <div className="min-h-screen bg-background text-text">
      <div className="mx-auto flex min-h-screen w-full max-w-[1600px]">
        <Sidebar worldId={worldId} bookId={bookId} />
        <div className="flex min-h-screen min-w-0 flex-1 flex-col">
          <Topbar />
          <main className="flex-1 overflow-y-auto p-6 lg:p-8">
            <Outlet />
          </main>
        </div>
      </div>
    </div>
  );
}
