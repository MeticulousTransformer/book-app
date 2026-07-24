import { useState } from "react";
import { searchApi } from "../../lib/api/searchApi";
import { Button } from "../ui/Button";
import { ErrorState } from "../ui/ErrorState";
import { Input } from "../ui/Input";

export function SearchBar({
  initialQuery = "",
  worldId,
  bookId,
  types,
  limit = 30,
  placeholder = "Search by title, name, or keyword...",
  onResults,
  onError,
  className,
}) {
  const [query, setQuery] = useState(initialQuery);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function runSearch(event) {
    event.preventDefault();
    const normalized = query.trim();
    if (!normalized) return;

    setLoading(true);
    setError(null);

    try {
      const response = await searchApi.run({
        q: normalized,
        world_id: worldId,
        book_id: bookId,
        types,
        limit,
      });
      onResults?.(response.results || [], response);
    } catch (requestError) {
      const nextError = requestError?.message || "Search failed.";
      setError(nextError);
      onError?.(nextError);
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={runSearch} className={className}>
      <div className="flex flex-col gap-3 md:flex-row">
        <Input
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder={placeholder}
        />
        <Button type="submit" className="md:w-40" disabled={loading}>
          {loading ? "Searching..." : "Search"}
        </Button>
      </div>
      {error ? <div className="mt-3"><ErrorState message={error} /></div> : null}
    </form>
  );
}
