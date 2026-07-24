import { useLocation } from "react-router-dom";

const titleMap = [
  { startsWith: "/search", title: "Search" },
  { startsWith: "/worlds/", includes: "/gallery", title: "Gallery" },
  { startsWith: "/entries/", includes: "/edit", title: "Entry Editor" },
  { startsWith: "/worlds/", includes: "/sections", title: "Section Explorer" },
  { startsWith: "/worlds/", includes: "/books/", title: "Book Dashboard" },
  { startsWith: "/worlds/", title: "World Dashboard" },
  { startsWith: "/", title: "Home" },
];

function resolveTitle(pathname) {
  for (const item of titleMap) {
    const starts = pathname.startsWith(item.startsWith);
    const includes = item.includes ? pathname.includes(item.includes) : true;
    if (starts && includes) {
      return item.title;
    }
  }
  return "Book App";
}

export function Topbar() {
  const location = useLocation();
  const title = resolveTitle(location.pathname);

  return (
    <header className="border-b border-border bg-surface/75 px-6 py-4 backdrop-blur lg:px-8">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.2em] text-muted">Workspace</p>
          <h2 className="text-xl font-semibold">{title}</h2>
        </div>
      </div>
    </header>
  );
}
