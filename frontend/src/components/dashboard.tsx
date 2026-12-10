"use client"

import Link from "next/link"
import { motion } from "framer-motion"
import { ArrowRight, BookOpen, Languages } from "lucide-react"
import { useEffect, useState } from "react"
import { api } from "@/lib/api"
import { DEVELOPMENT_LEARNER_ID } from "@/lib/config"
import { useLearnerStore } from "@/stores/learner-store"
import type { Course, UserStats } from "@/types/api"
import { TopNav } from "./top-nav"
import { ErrorState } from "./error-state"
import { DashboardSkeleton } from "./loading-skeleton"
import { DailyGoalCard } from "./daily-goal-card"

export function Dashboard() {
  const [courses, setCourses] = useState<Course[]>([])
  const [stats, setStats] = useState<UserStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [retryKey, setRetryKey] = useState(0)
  const setSelectedCourseId = useLearnerStore(
    (state) => state.setSelectedCourseId,
  )

  useEffect(() => {
    let active = true

    async function load() {
      setLoading(true)
      setError("")
      try {
        const [courseResult, statsResult] = await Promise.all([
          api.getCourses(),
          api.getUserStats(DEVELOPMENT_LEARNER_ID).catch(() => null),
        ])
        if (!active) return
        setCourses(courseResult)
        setStats(statsResult)
      } catch (loadError) {
        if (!active) return
        setError(
          loadError instanceof Error
            ? loadError.message
            : "The learning dashboard could not be loaded.",
        )
      } finally {
        if (active) setLoading(false)
      }
    }

    void load()
    return () => {
      active = false
    }
  }, [retryKey])

  return (
    <div className="min-h-screen bg-[#f7fbff]">
      <TopNav stats={stats} />
      {loading ? (
        <DashboardSkeleton />
      ) : error ? (
        <ErrorState message={error} onRetry={() => setRetryKey((key) => key + 1)} />
      ) : (
        <main className="mx-auto max-w-5xl px-4 py-8 sm:px-6">
          <section className="overflow-hidden rounded-3xl bg-slate-900 px-6 py-8 text-white sm:px-10 sm:py-10">
            <div className="flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
              <div>
                <p className="mb-2 text-sm font-black uppercase tracking-[0.18em] text-green-300">
                  Your language journey
                </p>
                <h1 className="text-3xl font-black tracking-tight sm:text-4xl">
                  Keep moving forward
                </h1>
                <p className="mt-3 max-w-xl text-sm leading-6 text-slate-300 sm:text-base">
                  Choose a course and build a little more confidence every day.
                </p>
              </div>
              <Languages className="hidden size-24 text-green-400/70 md:block" />
            </div>
          </section>
          <DailyGoalCard />

          {courses.length === 0 ? (
            <div className="mt-8 rounded-3xl border border-dashed border-slate-300 bg-white p-10 text-center">
              <BookOpen className="mx-auto size-10 text-slate-400" />
              <h2 className="mt-4 text-xl font-black text-slate-900">
                No courses available
              </h2>
              <p className="mt-2 text-sm text-slate-500">
                New learning paths will appear here when they are added.
              </p>
            </div>
          ) : (
            <section className="mt-8">
              <h2 className="mb-4 text-xl font-black text-slate-900">
                Available courses
              </h2>
              <div className="grid gap-4 md:grid-cols-2">
                {courses.map((course, index) => (
                  <motion.div
                    key={course.id}
                    initial={{ opacity: 0, y: 12 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: index * 0.06 }}
                  >
                    <Link
                      href={`/course/${course.id}`}
                      onClick={() => setSelectedCourseId(course.id)}
                      className="group block rounded-3xl border border-slate-200 bg-white p-6 shadow-[0_8px_24px_rgba(15,23,42,0.06)] transition hover:-translate-y-1 hover:border-green-300 hover:shadow-[0_12px_30px_rgba(22,163,74,0.12)]"
                    >
                      <div className="flex items-start justify-between gap-4">
                        <div className="grid size-12 place-items-center rounded-2xl bg-green-100 text-green-700">
                          <Languages className="size-6" />
                        </div>
                        <ArrowRight className="mt-2 size-5 text-slate-300 transition group-hover:translate-x-1 group-hover:text-green-600" />
                      </div>
                      <p className="mt-5 text-xs font-black uppercase tracking-widest text-sky-600">
                        {course.source_language} → {course.target_language}
                      </p>
                      <h3 className="mt-1 text-2xl font-black text-slate-900">
                        {course.title}
                      </h3>
                      <p className="mt-2 line-clamp-2 text-sm leading-6 text-slate-500">
                        {course.description ?? "Continue building practical language skills."}
                      </p>
                    </Link>
                  </motion.div>
                ))}
              </div>
            </section>
          )}
        </main>
      )}
    </div>
  )
}
