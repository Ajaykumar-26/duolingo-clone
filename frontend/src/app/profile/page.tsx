"use client"

import { Award, Flame, Heart, Sparkles, Target } from "lucide-react"
import { useEffect, useState } from "react"
import { api } from "@/lib/api"
import { DEVELOPMENT_LEARNER_ID } from "@/lib/config"
import type { HeartStatus, Profile as ProfileData, UserStats } from "@/types/api"
import { TopNav } from "@/components/top-nav"
import { ErrorState } from "@/components/error-state"
import { DashboardSkeleton } from "@/components/loading-skeleton"

export default function ProfilePage() {
  const [profile, setProfile] = useState<ProfileData | null>(null)
  const [stats, setStats] = useState<UserStats | null>(null)
  const [hearts, setHearts] = useState<HeartStatus | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [retryKey, setRetryKey] = useState(0)

  useEffect(() => {
    let active = true
    const timer = window.setTimeout(() => {
      setLoading(true)
      setError("")
      Promise.all([
        api.getProfile(DEVELOPMENT_LEARNER_ID),
        api.getUserStats(DEVELOPMENT_LEARNER_ID),
        api.getHearts(DEVELOPMENT_LEARNER_ID),
      ])
        .then(([profileResult, statsResult, heartResult]) => {
          if (!active) return
          setProfile(profileResult)
          setStats(statsResult)
          setHearts(heartResult)
        })
        .catch((loadError) => {
          if (active) {
            setError(
              loadError instanceof Error
                ? loadError.message
                : "Profile could not be loaded.",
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

  if (error || !profile) {
    return (
      <div className="min-h-screen bg-[#f7fbff]">
        <TopNav stats={stats} />
        <ErrorState
          message={error || "Profile could not be loaded."}
          onRetry={() => setRetryKey((key) => key + 1)}
        />
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-[#f7fbff] pb-20 md:pb-0">
      <TopNav stats={stats} />
      <main className="mx-auto max-w-4xl px-4 py-8 sm:px-6">
        <section className="rounded-3xl bg-slate-900 px-6 py-8 text-white sm:px-9">
          <div className="flex items-center gap-4">
            <div className="grid size-16 place-items-center rounded-full bg-violet-400 text-2xl font-black">
              {profile.username.slice(0, 1).toUpperCase()}
            </div>
            <div>
              <p className="text-xs font-black uppercase tracking-widest text-slate-400">
                Learner profile
              </p>
              <h1 className="mt-1 text-3xl font-black">{profile.username}</h1>
            </div>
          </div>
          <div className="mt-7 grid grid-cols-2 gap-3 sm:grid-cols-4">
            <ProfileStat icon={<Sparkles />} label="Total XP" value={profile.xp} />
            <ProfileStat icon={<Flame />} label="Streak" value={profile.current_streak} />
            <ProfileStat icon={<Heart />} label="Hearts" value={profile.hearts} />
            <ProfileStat icon={<Award />} label="Lessons" value={profile.total_completed_lessons} />
          </div>
        </section>

        <section className="mt-6 grid gap-4 md:grid-cols-2">
          <div className="rounded-3xl border border-slate-200 bg-white p-5">
            <div className="flex items-center gap-3">
              <Target className="size-5 text-amber-500" />
              <h2 className="font-black text-slate-900">Daily XP goal</h2>
            </div>
            <p className="mt-4 text-2xl font-black text-slate-900">
              {profile.today_xp} / {profile.daily_goal} XP
            </p>
            <div className="mt-3 h-3 overflow-hidden rounded-full bg-slate-100">
              <div
                className="h-full rounded-full bg-amber-400"
                style={{ width: `${profile.daily_goal_percentage}%` }}
              />
            </div>
          </div>

          <div className="rounded-3xl border border-slate-200 bg-white p-5">
            <div className="flex items-center gap-3">
              <Flame className="size-5 text-orange-500" />
              <h2 className="font-black text-slate-900">Streak</h2>
            </div>
            <p className="mt-4 text-2xl font-black text-slate-900">
              {profile.current_streak} days
            </p>
            <p className="mt-1 text-sm text-slate-500">
              Personal best: {profile.longest_streak} days
            </p>
          </div>
        </section>

        {hearts ? (
          <section className="mt-6 rounded-3xl border border-rose-100 bg-rose-50 p-5">
            <div className="flex items-center justify-between gap-3">
              <div className="flex items-center gap-3">
                <Heart className="size-5 text-rose-500" />
                <h2 className="font-black text-slate-900">Heart recovery</h2>
              </div>
              <span className="font-black text-rose-600">
                {hearts.hearts} / {hearts.max_hearts}
              </span>
            </div>
            {hearts.next_heart_at ? (
              <p className="mt-3 text-sm text-slate-500">
                Next heart: {new Date(hearts.next_heart_at).toLocaleTimeString([], {
                  hour: "2-digit",
                  minute: "2-digit",
                })}
              </p>
            ) : (
              <p className="mt-3 text-sm font-bold text-green-700">
                Hearts are full
              </p>
            )}
          </section>
        ) : null}

        <section className="mt-6 rounded-3xl border border-slate-200 bg-white p-5">
          <h2 className="font-black text-slate-900">Course progress</h2>
          <p className="mt-2 text-sm text-slate-500">
            {profile.completed_lessons} of {profile.total_lessons} lessons
          </p>
          <div className="mt-3 h-3 overflow-hidden rounded-full bg-slate-100">
            <div
              className="h-full rounded-full bg-green-500"
              style={{ width: `${profile.course_completion_percentage}%` }}
            />
          </div>
        </section>

        <section className="mt-6">
          <h2 className="text-xl font-black text-slate-900">Achievements</h2>
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            {profile.achievements.map((achievement) => (
              <article
                key={achievement.code}
                className={`rounded-2xl border p-4 ${
                  achievement.unlocked
                    ? "border-green-200 bg-green-50"
                    : "border-slate-200 bg-slate-50 opacity-70"
                }`}
              >
                <div className="flex items-start gap-3">
                  <div
                    className={`grid size-10 place-items-center rounded-full ${
                      achievement.unlocked
                        ? "bg-green-500 text-white"
                        : "bg-slate-200 text-slate-400"
                    }`}
                  >
                    <Award className="size-5" />
                  </div>
                  <div>
                    <h3 className="font-black text-slate-900">{achievement.name}</h3>
                    <p className="mt-1 text-xs leading-5 text-slate-500">
                      {achievement.description}
                    </p>
                  </div>
                </div>
              </article>
            ))}
          </div>
        </section>
      </main>
    </div>
  )
}

function ProfileStat({
  icon,
  label,
  value,
}: {
  icon: React.ReactNode
  label: string
  value: number
}) {
  return (
    <div className="rounded-2xl bg-white/10 px-3 py-4">
      <div className="mb-2 [&_svg]:size-5">{icon}</div>
      <p className="text-xl font-black">{value}</p>
      <p className="mt-1 text-xs font-bold text-slate-300">{label}</p>
    </div>
  )
}
