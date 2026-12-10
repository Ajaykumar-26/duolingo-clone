"use client"

import { Target } from "lucide-react"
import { useEffect, useState } from "react"
import { api } from "@/lib/api"
import { DEVELOPMENT_LEARNER_ID } from "@/lib/config"
import type { DailyGoal } from "@/types/api"

export function DailyGoalCard() {
  const [goal, setGoal] = useState<DailyGoal | null>(null)

  useEffect(() => {
    let active = true
    api
      .getDailyGoal(DEVELOPMENT_LEARNER_ID)
      .then((result) => {
        if (active) setGoal(result)
      })
      .catch(() => undefined)
    return () => {
      active = false
    }
  }, [])

  if (!goal) return null

  return (
    <section className="mt-6 rounded-3xl border border-amber-100 bg-amber-50 p-5 sm:flex sm:items-center sm:gap-5">
      <div className="grid size-12 shrink-0 place-items-center rounded-2xl bg-amber-400 text-white">
        <Target className="size-6" />
      </div>
      <div className="mt-3 flex-1 sm:mt-0">
        <div className="flex items-center justify-between gap-3">
          <div>
            <p className="text-xs font-black uppercase tracking-wider text-amber-700">
              Daily goal
            </p>
            <p className="mt-1 font-black text-slate-900">
              {goal.today_xp} / {goal.target_xp} XP
            </p>
          </div>
          {goal.goal_completed ? (
            <span className="rounded-full bg-green-100 px-3 py-1 text-xs font-black text-green-700">
              Complete
            </span>
          ) : (
            <span className="text-sm font-black text-amber-700">
              {goal.completion_percentage}%
            </span>
          )}
        </div>
        <div className="mt-3 h-3 overflow-hidden rounded-full bg-white">
          <div
            className="h-full rounded-full bg-amber-400"
            style={{ width: `${goal.completion_percentage}%` }}
          />
        </div>
      </div>
    </section>
  )
}
