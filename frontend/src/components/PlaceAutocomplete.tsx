import { useEffect, useState } from "react";

import { geocode } from "../api";
import type { PlaceResult } from "../types";

interface PlaceAutocompleteProps {
  value: PlaceResult | null;
  onChange: (place: PlaceResult | null) => void;
  disabled?: boolean;
  error?: string;
}

const MIN_QUERY_LENGTH = 2;
const DEBOUNCE_MS = 400;

function PlaceAutocomplete({
  value,
  onChange,
  disabled = false,
  error,
}: PlaceAutocompleteProps) {
  const [query, setQuery] = useState("");
  const [suggestions, setSuggestions] = useState<PlaceResult[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);
  const [searchError, setSearchError] = useState<string | null>(null);

  const trimmedQuery = query.trim();
  const hasSelectedQuery = value?.display_name === query;
  const canSearch =
    !disabled &&
    trimmedQuery.length >= MIN_QUERY_LENGTH &&
    !hasSelectedQuery;
  const showDropdown =
    canSearch &&
    (isLoading ||
      searchError !== null ||
      suggestions.length > 0 ||
      hasSearched);

  useEffect(() => {
    if (!canSearch) {
      setSuggestions([]);
      setHasSearched(false);
      setSearchError(null);
      setIsLoading(false);
      return;
    }

    let ignore = false;
    setSuggestions([]);
    setHasSearched(false);
    setSearchError(null);
    setIsLoading(false);

    const timeoutId = window.setTimeout(async () => {
      setIsLoading(true);

      try {
        const places = await geocode(trimmedQuery);
        if (!ignore) {
          setSuggestions(places);
          setHasSearched(true);
        }
      } catch (requestError) {
        if (!ignore) {
          setSuggestions([]);
          setHasSearched(true);
          setSearchError(
            requestError instanceof Error
              ? requestError.message
              : "Không thể tìm địa điểm. Vui lòng thử lại.",
          );
        }
      } finally {
        if (!ignore) {
          setIsLoading(false);
        }
      }
    }, DEBOUNCE_MS);

    return () => {
      ignore = true;
      window.clearTimeout(timeoutId);
    };
  }, [canSearch, trimmedQuery]);

  function handleInputChange(nextQuery: string) {
    setQuery(nextQuery);
    if (value !== null) {
      onChange(null);
    }
  }

  function handleSelect(place: PlaceResult) {
    setQuery(place.display_name);
    setSuggestions([]);
    setHasSearched(false);
    setSearchError(null);
    onChange(place);
  }

  return (
    <div className="relative">
      <label
        className="mb-2 block text-sm font-medium text-slate-200"
        htmlFor="birth-place"
      >
        Nơi sinh
      </label>
      <input
        aria-autocomplete="list"
        aria-controls="birth-place-options"
        aria-expanded={showDropdown}
        aria-invalid={Boolean(error)}
        autoComplete="off"
        className="w-full rounded-xl border border-slate-700 bg-slate-950/80 px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-500 focus:border-amber-300 focus:ring-2 focus:ring-amber-300/20 disabled:cursor-not-allowed disabled:opacity-60"
        disabled={disabled}
        id="birth-place"
        onChange={(event) => handleInputChange(event.target.value)}
        placeholder="Nhập thành phố hoặc địa danh"
        role="combobox"
        type="text"
        value={query}
      />

      {error ? (
        <p className="mt-2 text-sm text-rose-300">{error}</p>
      ) : null}

      {value ? (
        <p className="mt-2 text-xs leading-5 text-emerald-300">
          Đã chọn: {value.display_name} ({value.lat.toFixed(4)},{" "}
          {value.lng.toFixed(4)}) · {value.tz}
        </p>
      ) : (
        <p className="mt-2 text-xs text-slate-500">
          Gõ ít nhất 2 ký tự rồi chọn một địa điểm trong danh sách.
        </p>
      )}

      {showDropdown ? (
        <div
          className="absolute z-10 mt-2 max-h-64 w-full overflow-y-auto rounded-xl border border-slate-700 bg-slate-900 p-2 shadow-2xl shadow-slate-950/50"
          id="birth-place-options"
          role="listbox"
        >
          {isLoading ? (
            <p className="px-3 py-2 text-sm text-slate-400">
              Đang tìm địa điểm...
            </p>
          ) : null}

          {!isLoading && searchError ? (
            <p className="px-3 py-2 text-sm text-rose-300">{searchError}</p>
          ) : null}

          {!isLoading &&
          !searchError &&
          hasSearched &&
          suggestions.length === 0 ? (
            <p className="px-3 py-2 text-sm text-slate-400">
              Không tìm thấy địa điểm phù hợp.
            </p>
          ) : null}

          {!isLoading && !searchError
            ? suggestions.map((place) => (
                <button
                  className="block w-full rounded-lg px-3 py-2 text-left text-sm leading-5 text-slate-200 transition hover:bg-slate-800 hover:text-amber-200 focus:bg-slate-800 focus:text-amber-200 focus:outline-none"
                  key={`${place.lat}-${place.lng}-${place.display_name}`}
                  onClick={() => handleSelect(place)}
                  role="option"
                  type="button"
                >
                  {place.display_name}
                </button>
              ))
            : null}
        </div>
      ) : null}
    </div>
  );
}

export default PlaceAutocomplete;
