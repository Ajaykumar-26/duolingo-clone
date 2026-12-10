"use client"

import Link from "next/link"
import { Flame, Gem, Heart, Sparkles, Trophy, UserRound } from "lucide-react"
import type { Course, UserStats } from "@/types/api"

interface TopNavProps {
  course?: Course
  stats: UserStats | null
}

export function TopNav({ course, stats }: TopNavProps) {
  return (
    <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/95 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
        <Link
          href="/"
          className="flex items-center gap-2 rounded-lg focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-green-600"
          aria-label="Go to Lingua Path dashboard"
        >
          <span className="grid size-9 place-items-center rounded-xl bg-green-500 text-lg font-black text-white shadow-[0_3px_0_#16a34a]">
            L
          </span>
          <span className="hidden text-lg font-black tracking-tight text-slate-900 sm:block">
            Lingua Path
          </span>
        </Link>

        {course ? (
          <div className="hidden rounded-full bg-sky-50 px-4 py-2 text-sm font-bold text-sky-700 md:block">
            {course.source_language} → {course.target_language}
          </div>
        ) : null}

        <nav className="hidden items-center gap-1 md:flex" aria-label="Main navigation">
          <Link href="/" className="rounded-xl px-3 py-2 text-sm font-black text-slate-600 hover:bg-slate-100">
            Learn
          </Link>
          <Link href="/leaderboard" className="inline-flex items-center gap-1 rounded-xl px-3 py-2 text-sm font-black text-slate-600 hover:bg-slate-100">
            <Trophy className="size-4" />
            Leaderboard
          </Link>
          <Link href="/profile" className="rounded-xl px-3 py-2 text-sm font-black text-slate-600 hover:bg-slate-100">
            Profile
          </Link>
        </nav>

        <div className="flex items-center gap-2 sm:gap-4">
          <Stat icon={<Flame />} value={stats?.current_streak} label="Streak" color="text-orange-500" />
          <Stat icon={<Sparkles />} value={stats?.xp} label="XP" color="text-amber-500" />
          <Stat icon={<Gem />} value={stats?.gems} label="Gems" color="text-sky-500" />
          <Stat icon={<Heart />} value={stats?.hearts} label="Hearts" color="text-rose-500" />
          <Link href="/profile" className="grid size-9 place-items-center rounded-full bg-violet-100 text-violet-700" aria-label="Learner profile">
            <UserRound className="size-5" />
          </Link>
        </div>
      </div>
      <nav className="fixed inset-x-0 bottom-0 z-50 grid grid-cols-3 border-t border-slate-200 bg-white px-2 py-2 md:hidden" aria-label="Mobile navigation">
        <Link href="/" className="rounded-xl py-2 text-center text-xs font-black text-slate-600">Learn</Link>
        <Link href="/leaderboard" className="rounded-xl py-2 text-center text-xs font-black text-slate-600">Leaderboard</Link>
        <Link href="/profile" className="rounded-xl py-2 text-center text-xs font-black text-slate-600">Profile</Link>
      </nav>
    </header>
  )
}

function Stat({
  icon,
  value,
  label,
  color,
}: {
  icon: React.ReactNode
  value: number | undefined
  label: string
  color: string
}) {
  return (
    <div className={`flex items-center gap-1.5 text-sm font-black ${color}`} title={label}>
      <span className="[&_svg]:size-5">{icon}</span>
      <span>{value ?? "—"}</span>
      <span className="hidden lg:inline">{label === "Streak" ? "days" : ""}</span>
    </div>
  )
}
