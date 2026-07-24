import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { entriesApi } from "../../lib/api/entriesApi";
import { entitiesApi } from "../../lib/api/entitiesApi";

const AUTOSAVE_DELAY_MS = 1400;

function countWords(value) {
  const normalized = (value || "").trim();
  if (!normalized) {
    return 0;
  }
  return normalized.split(/\s+/).length;
}

function detectFavoriteField(entry) {
  if (Object.prototype.hasOwnProperty.call(entry, "is_favorite")) {
    return "is_favorite";
  }
  if (Object.prototype.hasOwnProperty.call(entry, "is_pinned")) {
    return "is_pinned";
  }
  return null;
}

function normalizeIdList(ids) {
  return Array.from(
    new Set(
      (ids || [])
        .map((id) => Number(id))
        .filter((id) => Number.isInteger(id) && id > 0)
    )
  ).sort((a, b) => a - b);
}

function buildSavePayload(draft, favoriteField) {
  const payload = {
    title: draft.title,
    content: draft.content,
    tag_ids: normalizeIdList(draft.tag_ids),
    character_ids: normalizeIdList(draft.character_ids),
    place_ids: normalizeIdList(draft.place_ids),
    event_ids: normalizeIdList(draft.event_ids),
  };
  if (favoriteField) {
    payload[favoriteField] = Boolean(draft.favorite);
  }
  return payload;
}

function serializePayload(payload) {
  return JSON.stringify({
    title: payload.title,
    content: payload.content,
    tag_ids: payload.tag_ids,
    character_ids: payload.character_ids,
    place_ids: payload.place_ids,
    event_ids: payload.event_ids,
    is_favorite: payload.is_favorite,
    is_pinned: payload.is_pinned,
  });
}

function buildRelationLoadError(failures) {
  if (!failures.length) {
    return null;
  }
  return `Could not load ${failures.join(", ")}.`;
}

export function useEntryEditor(entryId) {
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(null);
  const [saveError, setSaveError] = useState(null);
  const [tagsError, setTagsError] = useState(null);
  const [tagsLoading, setTagsLoading] = useState(false);
  const [relationsError, setRelationsError] = useState(null);
  const [relationsLoading, setRelationsLoading] = useState(false);
  const [worldId, setWorldId] = useState(null);
  const [previewMode, setPreviewMode] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [lastSavedAt, setLastSavedAt] = useState(null);
  const [favoriteField, setFavoriteField] = useState(null);
  const [availableTags, setAvailableTags] = useState([]);
  const [availableCharacters, setAvailableCharacters] = useState([]);
  const [availablePlaces, setAvailablePlaces] = useState([]);
  const [availableEvents, setAvailableEvents] = useState([]);
  const [entryDraft, setEntryDraft] = useState({
    title: "",
    content: "",
    tag_ids: [],
    character_ids: [],
    place_ids: [],
    event_ids: [],
    favorite: false,
  });

  const autosaveTimerRef = useRef(null);
  const initializedRef = useRef(false);
  const savingRef = useRef(false);
  const pendingPayloadRef = useRef(null);
  const lastSavedPayloadRef = useRef("");

  const savePayload = useMemo(
    () => buildSavePayload(entryDraft, favoriteField),
    [entryDraft, favoriteField]
  );
  const payloadHash = useMemo(() => serializePayload(savePayload), [savePayload]);
  const dirty = initializedRef.current && payloadHash !== lastSavedPayloadRef.current;
  const wordCount = useMemo(() => countWords(entryDraft.content), [entryDraft.content]);
  const favoriteSupported = Boolean(favoriteField);

  const persist = useCallback(
    async (payload, { manual = false } = {}) => {
      const nextHash = serializePayload(payload);
      if (!manual && nextHash === lastSavedPayloadRef.current) {
        return;
      }

      if (savingRef.current) {
        pendingPayloadRef.current = payload;
        return;
      }

      savingRef.current = true;
      setIsSaving(true);
      setSaveError(null);

      try {
        await entriesApi.update(entryId, payload);
        lastSavedPayloadRef.current = nextHash;
        setLastSavedAt(new Date());
      } catch (error) {
        setSaveError(error?.message || "Autosave failed.");
      } finally {
        savingRef.current = false;
        setIsSaving(false);
        const queuedPayload = pendingPayloadRef.current;
        pendingPayloadRef.current = null;
        if (queuedPayload) {
          persist(queuedPayload);
        }
      }
    },
    [entryId]
  );

  useEffect(() => {
    let mounted = true;
    const controller = new AbortController();

    async function loadEntry() {
      setLoading(true);
      setLoadError(null);
      setTagsError(null);
      setRelationsError(null);
      setAvailableTags([]);
      setAvailableCharacters([]);
      setAvailablePlaces([]);
      setAvailableEvents([]);
      setWorldId(null);
      initializedRef.current = false;
      if (autosaveTimerRef.current) {
        clearTimeout(autosaveTimerRef.current);
      }

      try {
        const entry = await entriesApi.get(entryId, { signal: controller.signal });
        if (!mounted) {
          return;
        }

        const resolvedFavoriteField = detectFavoriteField(entry);
        setFavoriteField(resolvedFavoriteField);

        const nextDraft = {
          title: entry.title || "",
          content: entry.content || "",
          tag_ids: normalizeIdList(entry.tag_ids),
          character_ids: normalizeIdList(entry.character_ids),
          place_ids: normalizeIdList(entry.place_ids),
          event_ids: normalizeIdList(entry.event_ids),
          favorite: resolvedFavoriteField ? Boolean(entry[resolvedFavoriteField]) : false,
        };
        setEntryDraft(nextDraft);
        setWorldId(entry.world_id ?? null);

        const initialPayload = buildSavePayload(nextDraft, resolvedFavoriteField);
        lastSavedPayloadRef.current = serializePayload(initialPayload);
        setLastSavedAt(entry.updated_at ? new Date(entry.updated_at) : new Date());
        initializedRef.current = true;

        if (entry.world_id) {
          setTagsLoading(true);
          setRelationsLoading(true);

          const [tagsResult, charactersResult, placesResult, eventsResult] = await Promise.allSettled([
            entitiesApi.listTags(entry.world_id, undefined, { signal: controller.signal }),
            entitiesApi.listCharacters(entry.world_id, undefined, { signal: controller.signal }),
            entitiesApi.listPlaces(entry.world_id, undefined, { signal: controller.signal }),
            entitiesApi.listEvents(entry.world_id, undefined, { signal: controller.signal }),
          ]);

          if (!mounted) {
            return;
          }

          if (tagsResult.status === "fulfilled") {
            setAvailableTags(tagsResult.value || []);
          } else {
            setTagsError(tagsResult.reason?.message || "Could not load tags.");
          }

          const relationFailures = [];
          if (charactersResult.status === "fulfilled") {
            setAvailableCharacters(charactersResult.value || []);
          } else {
            relationFailures.push("characters");
          }
          if (placesResult.status === "fulfilled") {
            setAvailablePlaces(placesResult.value || []);
          } else {
            relationFailures.push("places");
          }
          if (eventsResult.status === "fulfilled") {
            setAvailableEvents(eventsResult.value || []);
          } else {
            relationFailures.push("events");
          }
          setRelationsError(buildRelationLoadError(relationFailures));

          setTagsLoading(false);
          setRelationsLoading(false);
        }
      } catch (error) {
        if (mounted && error?.name !== "AbortError") {
          setLoadError(error?.message || "Could not load entry.");
        }
      } finally {
        if (mounted) {
          setLoading(false);
          setTagsLoading(false);
          setRelationsLoading(false);
        }
      }
    }

    loadEntry();
    return () => {
      mounted = false;
      controller.abort();
      if (autosaveTimerRef.current) {
        clearTimeout(autosaveTimerRef.current);
      }
    };
  }, [entryId]);

  useEffect(() => {
    if (!initializedRef.current || !dirty) {
      return;
    }

    if (autosaveTimerRef.current) {
      clearTimeout(autosaveTimerRef.current);
    }
    autosaveTimerRef.current = setTimeout(() => {
      persist(savePayload);
    }, AUTOSAVE_DELAY_MS);

    return () => {
      if (autosaveTimerRef.current) {
        clearTimeout(autosaveTimerRef.current);
      }
    };
  }, [dirty, persist, savePayload]);

  const setTitle = useCallback((title) => {
    setEntryDraft((current) => ({ ...current, title }));
  }, []);

  const setContent = useCallback((content) => {
    setEntryDraft((current) => ({ ...current, content }));
  }, []);

  const toggleId = useCallback((field, idValue) => {
    const normalizedId = Number(idValue);
    if (!Number.isInteger(normalizedId) || normalizedId <= 0) {
      return;
    }
    setEntryDraft((current) => {
      const currentIds = current[field] || [];
      const exists = currentIds.includes(normalizedId);
      const nextIds = exists
        ? currentIds.filter((id) => id !== normalizedId)
        : [...currentIds, normalizedId];
      return {
        ...current,
        [field]: normalizeIdList(nextIds),
      };
    });
  }, []);

  const toggleTag = useCallback((tagId) => {
    toggleId("tag_ids", tagId);
  }, [toggleId]);

  const toggleCharacter = useCallback((entityId) => {
    toggleId("character_ids", entityId);
  }, [toggleId]);

  const togglePlace = useCallback((entityId) => {
    toggleId("place_ids", entityId);
  }, [toggleId]);

  const toggleEvent = useCallback((entityId) => {
    toggleId("event_ids", entityId);
  }, [toggleId]);

  const toggleFavorite = useCallback(() => {
    if (!favoriteSupported) {
      return;
    }
    setEntryDraft((current) => ({
      ...current,
      favorite: !current.favorite,
    }));
  }, [favoriteSupported]);

  const saveNow = useCallback(() => {
    if (autosaveTimerRef.current) {
      clearTimeout(autosaveTimerRef.current);
    }
    return persist(savePayload, { manual: true });
  }, [persist, savePayload]);

  return {
    loading,
    loadError,
    saveError,
    tagsError,
    tagsLoading,
    relationsError,
    relationsLoading,
    worldId,
    previewMode,
    setPreviewMode,
    isSaving,
    lastSavedAt,
    dirty,
    favoriteSupported,
    draft: entryDraft,
    availableTags,
    availableCharacters,
    availablePlaces,
    availableEvents,
    wordCount,
    setTitle,
    setContent,
    toggleTag,
    toggleCharacter,
    togglePlace,
    toggleEvent,
    toggleFavorite,
    saveNow,
  };
}
