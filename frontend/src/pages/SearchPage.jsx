import { useEffect, useMemo, useState } from "react";
import { SearchBar } from "../components/core/SearchBar";
import { Card } from "../components/ui/Card";
import { ErrorState } from "../components/ui/ErrorState";
import { PageHeader } from "../components/ui/PageHeader";
import { SearchResultsList } from "../features/search/SearchResultsList";
import { SEARCH_TYPE_OPTIONS } from "../features/search/searchConfig";
import { useAsyncData } from "../hooks/useAsyncData";
import { booksApi } from "../lib/api/booksApi";
import { worldsApi } from "../lib/api/worldsApi";

function normalizeId(value) {
  if (value === "" || value === null || value === undefined) {
    return null;
  }
  const parsed = Number(value);
  return Number.isInteger(parsed) && parsed > 0 ? parsed : null;
}

export function SearchPage() {
  const [results, setResults] = useState([]);
  const [total, setTotal] = useState(0);
  const [selectedWorldId, setSelectedWorldId] = useState(null);
  const [selectedBookId, setSelectedBookId] = useState(null);
  const [selectedTypes, setSelectedTypes] = useState(() =>
    SEARCH_TYPE_OPTIONS.map((option) => option.value)
  );

  const worldsQuery = useAsyncData((signal) => worldsApi.list(undefined, { signal }), []);
  const booksQuery = useAsyncData(
    (signal) =>
      selectedWorldId ? booksApi.listByWorld(selectedWorldId, undefined, { signal }) : Promise.resolve([]),
    [selectedWorldId]
  );

  useEffect(() => {
    if (!selectedWorldId) {
      setSelectedBookId(null);
      return;
    }
    if (!booksQuery.data?.some((book) => book.id === selectedBookId)) {
      setSelectedBookId(null);
    }
  }, [booksQuery.data, selectedBookId, selectedWorldId]);

  const selectedBookExists = useMemo(
    () => (booksQuery.data || []).some((book) => book.id === selectedBookId),
    [booksQuery.data, selectedBookId]
  );

  return (
    <div className="space-y-6">
      <PageHeader
        title="Search"
        description="Find worlds, books, entries, characters, places, and events from one place."
      />

      <Card className="space-y-4">
        <h3 className="text-sm font-semibold uppercase tracking-[0.12em] text-muted">Filters</h3>
        <div className="grid gap-3 md:grid-cols-2">
          <label className="space-y-1">
            <span className="text-xs text-muted">World</span>
            <select
              value={selectedWorldId ?? ""}
              onChange={(event) => setSelectedWorldId(normalizeId(event.target.value))}
              className="w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-text outline-none transition focus:border-accent"
            >
              <option value="">All worlds</option>
              {(worldsQuery.data || []).map((world) => (
                <option key={world.id} value={world.id}>
                  {world.name}
                </option>
              ))}
            </select>
          </label>

          <label className="space-y-1">
            <span className="text-xs text-muted">Book</span>
            <select
              value={selectedBookExists ? selectedBookId : ""}
              onChange={(event) => setSelectedBookId(normalizeId(event.target.value))}
              disabled={!selectedWorldId || booksQuery.loading}
              className="w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-text outline-none transition focus:border-accent disabled:cursor-not-allowed disabled:opacity-60"
            >
              <option value="">All books</option>
              {(booksQuery.data || []).map((book) => (
                <option key={book.id} value={book.id}>
                  {book.title}
                </option>
              ))}
            </select>
          </label>
        </div>

        <div className="space-y-2">
          <p className="text-xs text-muted">Types</p>
          <div className="flex flex-wrap gap-2">
            {SEARCH_TYPE_OPTIONS.map((option) => {
              const active = selectedTypes.includes(option.value);
              return (
                <button
                  key={option.value}
                  type="button"
                  onClick={() =>
                    setSelectedTypes((current) =>
                      current.includes(option.value)
                        ? current.length === 1
                          ? current
                          : current.filter((value) => value !== option.value)
                        : [...current, option.value]
                    )
                  }
                  className={
                    active
                      ? "rounded-full border border-accent bg-accent/15 px-3 py-1 text-xs"
                      : "rounded-full border border-border bg-surface px-3 py-1 text-xs text-muted transition hover:border-accent/60 hover:text-text"
                  }
                >
                  {option.label}
                </button>
              );
            })}
          </div>
        </div>

        {worldsQuery.error ? <ErrorState message={worldsQuery.error} /> : null}
        {booksQuery.error ? <ErrorState message={booksQuery.error} /> : null}
      </Card>

      <SearchBar
        worldId={selectedWorldId}
        bookId={selectedBookId}
        types={selectedTypes}
        onResults={(items, response) => {
          setResults(items);
          setTotal(response?.total || items.length);
        }}
      />

      <SearchResultsList items={results} total={total} />
    </div>
  );
}
