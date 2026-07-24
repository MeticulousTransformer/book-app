export const SEARCH_TYPE_OPTIONS = [
  { value: "world", label: "Worlds" },
  { value: "book", label: "Books" },
  { value: "entry", label: "Entries" },
  { value: "character", label: "Characters" },
  { value: "place", label: "Places" },
  { value: "event", label: "Events" },
];

export function getSearchResultHref(item) {
  if (!item) {
    return null;
  }
  if (item.type === "world") {
    return `/worlds/${item.id}`;
  }
  if (item.type === "book" && item.world_id) {
    return `/worlds/${item.world_id}/books/${item.id}`;
  }
  if (item.type === "entry") {
    return `/entries/${item.id}/edit`;
  }
  if (
    (item.type === "character" || item.type === "place" || item.type === "event") &&
    item.world_id
  ) {
    return `/worlds/${item.world_id}/entities/${item.type}/${item.id}`;
  }
  if ((item.type === "main_section" || item.type === "subsection") && item.world_id && item.book_id) {
    return `/worlds/${item.world_id}/books/${item.book_id}/sections`;
  }
  return null;
}
