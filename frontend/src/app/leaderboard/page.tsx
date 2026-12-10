"use client"

import { Crown, Trophy } from "lucide-react"
import { useEffect, useState } from "react"
import { api } from "@/lib/api"
import { DEVELOPMENT_LEARNER_ID } from "@/lib/config"
import type { LeaderboardEntry, UserStats } from "@/types/api"
import { TopNav } from "@/components/top-nav"
import { ErrorState } from "@/components/error-state"
import { DashboardSkeleton } from "@/components/loading-skeleton"

export default function LeaderboardPage() {
  const [entries, setEntries] = useState<LeaderboardEntry[]>([])
  const [stats, setStats] = useState<UserStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [retryKey, setRetryKey] = useState(0)

  useEffect(() => {
    let active = true
    const timer = window.setTimeout(() => {
      setLoading(true)
      setError("")
      Promise.all([
        api.getLeaderboard(10),
        api.getUserStats(DEVELOPMENT_LEARNER_ID).catch(() => null),
      ])
        .then(([leaderboard, learnerStats]) => {
          if (!active) return
          setEntries(leaderboard)
          setStats(learnerStats)
        })
        .catch((loadError) => {
          if (active) {
            setError(
              loadError instanceof Error
                ? loadError.message
                : "Leaderboard could not be loaded.",
            )
          }
        })
        .finally(() => {
          if (active) setLoading(false)
        })
    }, 0)
    return () => {
      active = false
      window.clearTimeout(timer)
    }
  }, [retryKey])

  if (loading) {
    return (
      <div className="min-h-screen bg-[#f7fbff]">
        <TopNav stats={null} />
        <DashboardSkeleton />
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-[#f7fbff]">
        <TopNav stats={null} />
        <ErrorState
          message={error}
          onRetry={() => setRetryKey((key) => key + 1)}
        />
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-[#f7fbff] pb-16 md:pb-0">
      <TopNav stats={stats} />
      <main className="mx-auto max-w-3xl px-4 py-8 sm:px-6">
        <div className="text-center">
          <div className="mx-auto grid size-14 place-items-center rounded-2xl bg-amber-100 text-amber-600">
            <Trophy className="size-8" />
          </div>
          <h1 className="mt-4 text-3xl font-black text-slate-900">
            Leaderboard
          </h1>
          <p className="mt-2 text-sm text-slate-500">
            Ranked by total XP
          </p>
        </div>

        {entries.length === 0 ? (
          <div className="mt-8 rounded-3xl border border-dashed border-slate-300 bg-white p-10 text-center">
            <p className="font-bold text-slate-500">No learners have XP yet.</p>
          </div>
        ) : (
          <div className="mt-8 space-y-3">
            {entries.map((entry) => (
              <article
                key={entry.user_id}
                className={`flex items-center gap-4 rounded-2xl border px-4 py-4 ${
                  entry.user_id === DEVELOPMENT_LEARNER_ID
                    ? "border-green-300 bg-green-50"
                    : "border-slate-200 bg-white"
                }`}
              >
                <div
                  className={`grid size-11 place-items-center rounded-full text-sm font-black ${
                    entry.rank === 1
                      ? "bg-amber-100 text-amber-700"
                      : "bg-slate-100 text-slate-600"
                  }`}
                >
                  {entry.rank === 1 ? (
                    <Crown className="size-5" />
                  ) : (
                    entry.rank
                  )}
                </div>
                <div className="min-w-0 flex-1">
                  <p className="truncate font-black text-slate-900">
                    {entry.username}
                    {entry.user_id === DEVELOPMENT_LEARNER_ID ? (
                      <span className="ml-2 text-xs text-green-600">You</span>
                    ) : null}
                  </p>
                </div>
                <p className="font-black text-sky-600">{entry.xp} XP</p>
              </article>
            ))}
          </div>
        )}
      </main>
    </div>
  )
}
