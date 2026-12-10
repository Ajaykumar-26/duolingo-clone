"use client"

import { AlertCircle, RefreshCw } from "lucide-react"

export function ErrorState({
  message,
  onRetry,
}: {
  message: string
  onRetry: () => void
}) {
  return (
    <div className="mx-auto my-12 max-w-lg rounded-3xl border border-red-100 bg-red-50 p-6 text-center">
      <AlertCircle className="mx-auto mb-3 size-8 text-red-500" />
      <p className="font-bold text-red-800">{message}</p>
      <button
        type="button"
        onClick={onRetry}
        className="mt-5 inline-flex items-center gap-2 rounded-xl bg-white px-4 py-2.5 text-sm font-black text-slate-700 shadow-sm transition hover:-translate-y-0.5"
      >
        <RefreshCw className="size-4" />
        Try again
      </button>
    </div>
  )
}
