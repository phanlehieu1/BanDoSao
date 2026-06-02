import { useState, type FormEvent } from "react";

import type { ChartRequest, PlaceResult } from "../types";
import PlaceAutocomplete from "./PlaceAutocomplete";

interface BirthFormProps {
  isSubmitting: boolean;
  onSubmit: (request: ChartRequest) => void;
}

interface FormErrors {
  name?: string;
  date?: string;
  time?: string;
  place?: string;
}

const DATE_PATTERN = /^\d{4}-\d{2}-\d{2}$/;
const TIME_PATTERN = /^([01]\d|2[0-3]):[0-5]\d$/;
const inputClassName =
  "w-full rounded-xl border border-slate-700 bg-slate-950/80 px-4 py-3 text-sm text-white outline-none transition focus:border-amber-300 focus:ring-2 focus:ring-amber-300/20 disabled:cursor-not-allowed disabled:opacity-60";

function isValidDate(value: string) {
  if (!DATE_PATTERN.test(value)) {
    return false;
  }

  const [year, month, day] = value.split("-").map(Number);
  const date = new Date(Date.UTC(year, month - 1, day));

  return (
    date.getUTCFullYear() === year &&
    date.getUTCMonth() === month - 1 &&
    date.getUTCDate() === day
  );
}

function BirthForm({ isSubmitting, onSubmit }: BirthFormProps) {
  const [name, setName] = useState("");
  const [date, setDate] = useState("");
  const [time, setTime] = useState("");
  const [place, setPlace] = useState<PlaceResult | null>(null);
  const [errors, setErrors] = useState<FormErrors>({});

  function clearError(field: keyof FormErrors) {
    setErrors((currentErrors) => {
      if (!currentErrors[field]) {
        return currentErrors;
      }

      return { ...currentErrors, [field]: undefined };
    });
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const nextErrors: FormErrors = {};
    const trimmedName = name.trim();

    if (!trimmedName) {
      nextErrors.name = "Vui lòng nhập tên.";
    }

    if (!date) {
      nextErrors.date = "Vui lòng chọn ngày sinh.";
    } else if (!isValidDate(date)) {
      nextErrors.date = "Ngày sinh không đúng định dạng.";
    }

    if (!time) {
      nextErrors.time = "Vui lòng chọn giờ sinh.";
    } else if (!TIME_PATTERN.test(time)) {
      nextErrors.time = "Giờ sinh không đúng định dạng HH:MM.";
    }

    if (!place) {
      nextErrors.place = "Vui lòng chọn nơi sinh từ danh sách gợi ý.";
    }

    setErrors(nextErrors);

    if (Object.keys(nextErrors).length > 0 || !place) {
      return;
    }

    onSubmit({
      name: trimmedName,
      date,
      time,
      lat: place.lat,
      lng: place.lng,
      tz: place.tz,
    });
  }

  return (
    <form className="space-y-5" noValidate onSubmit={handleSubmit}>
      <div>
        <label
          className="mb-2 block text-sm font-medium text-slate-200"
          htmlFor="birth-name"
        >
          Tên
        </label>
        <input
          aria-invalid={Boolean(errors.name)}
          className={inputClassName}
          disabled={isSubmitting}
          id="birth-name"
          onChange={(event) => {
            setName(event.target.value);
            clearError("name");
          }}
          placeholder="Nguyễn Văn A"
          type="text"
          value={name}
        />
        {errors.name ? (
          <p className="mt-2 text-sm text-rose-300">{errors.name}</p>
        ) : null}
      </div>

      <div className="grid gap-5 sm:grid-cols-2">
        <div>
          <label
            className="mb-2 block text-sm font-medium text-slate-200"
            htmlFor="birth-date"
          >
            Ngày sinh
          </label>
          <input
            aria-invalid={Boolean(errors.date)}
            className={inputClassName}
            disabled={isSubmitting}
            id="birth-date"
            onChange={(event) => {
              setDate(event.target.value);
              clearError("date");
            }}
            type="date"
            value={date}
          />
          {errors.date ? (
            <p className="mt-2 text-sm text-rose-300">{errors.date}</p>
          ) : null}
        </div>

        <div>
          <label
            className="mb-2 block text-sm font-medium text-slate-200"
            htmlFor="birth-time"
          >
            Giờ sinh
          </label>
          <input
            aria-invalid={Boolean(errors.time)}
            className={inputClassName}
            disabled={isSubmitting}
            id="birth-time"
            onChange={(event) => {
              setTime(event.target.value);
              clearError("time");
            }}
            step="60"
            type="time"
            value={time}
          />
          {errors.time ? (
            <p className="mt-2 text-sm text-rose-300">{errors.time}</p>
          ) : null}
        </div>
      </div>

      <PlaceAutocomplete
        disabled={isSubmitting}
        error={errors.place}
        onChange={(selectedPlace) => {
          setPlace(selectedPlace);
          clearError("place");
        }}
        value={place}
      />

      <button
        className="w-full rounded-xl bg-amber-300 px-4 py-3 text-sm font-bold text-slate-950 transition hover:bg-amber-200 focus:outline-none focus:ring-2 focus:ring-amber-200 focus:ring-offset-2 focus:ring-offset-slate-900 disabled:cursor-not-allowed disabled:opacity-60"
        disabled={isSubmitting}
        type="submit"
      >
        {isSubmitting ? "Đang lập bản đồ sao..." : "Lập bản đồ sao"}
      </button>
    </form>
  );
}

export default BirthForm;
