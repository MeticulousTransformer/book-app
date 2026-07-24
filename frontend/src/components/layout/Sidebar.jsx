import { NavLink } from "react-router-dom";
import { clsx } from "../../lib/utils/clsx";

function SidebarLink({ to, label }) {
  return (
    <NavLink
      to={to}
      className={({ isActive }) =>
        clsx(
          "rounded-md px-3 py-2 text-sm transition-colors",
          isActive ? "bg-accent text-white" : "text-muted hover:bg-panel hover:text-text"
        )
      }
    >
      {label}
    </NavLink>
  );
}

function buildDefaultLinks(worldId, bookId) {
  const inWorld = Boolean(worldId);
  const inBook = Boolean(worldId && bookId);

  return [
    { to: "/", label: "Home" },
    { to: "/search", label: "Search" },
    ...(inWorld ? [{ to: `/worlds/${worldId}`, label: "World Dashboard" }] : []),
    ...(inBook ? [{ to: `/worlds/${worldId}/books/${bookId}`, label: "Book Dashboard" }] : []),
    ...(inBook
      ? [{ to: `/worlds/${worldId}/books/${bookId}/sections`, label: "Section Explorer" }]
      : []),
    ...(inWorld ? [{ to: `/worlds/${worldId}/gallery`, label: "Gallery" }] : []),
  ];
}

export function Sidebar({
  worldId,
  bookId,
  title = "Writer Console",
  subtitle = "Book App",
  links,
  className,
}) {
  const navigation = links || buildDefaultLinks(worldId, bookId);

  return (
    <aside className={clsx("hidden w-72 shrink-0 border-r border-border bg-surface p-5 lg:block", className)}>
      <div className="mb-6">
        <p className="text-xs uppercase tracking-[0.22em] text-muted">{subtitle}</p>
        <h1 className="mt-2 text-2xl font-semibold">{title}</h1>
      </div>

      <nav className="flex flex-col gap-1">
        {navigation.map((item) => (
          <SidebarLink key={`${item.to}-${item.label}`} to={item.to} label={item.label} />
        ))}
      </nav>
    </aside>
  );
}
