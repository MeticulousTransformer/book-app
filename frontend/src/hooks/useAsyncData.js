import { useEffect, useState } from "react";

export function useAsyncData(asyncFactory, deps = []) {
  const [state, setState] = useState({
    data: null,
    loading: true,
    error: null,
  });

  useEffect(() => {
    const controller = new AbortController();
    let isMounted = true;

    setState((current) => ({ ...current, loading: true, error: null }));
    asyncFactory(controller.signal)
      .then((data) => {
        if (!isMounted) return;
        setState({ data, loading: false, error: null });
      })
      .catch((error) => {
        if (!isMounted || error.name === "AbortError") return;
        setState({ data: null, loading: false, error: error.message || "Request failed." });
      });

    return () => {
      isMounted = false;
      controller.abort();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

  return state;
}
