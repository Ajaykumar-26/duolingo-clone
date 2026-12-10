"use client"

import Link from "next/link"
import { motion } from "framer-motion"
import {
  ArrowLeft,
  Check,
  Crown,
  LockKeyhole,
  Play,
} from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { api } from "@/lib/api"
import { DEVELOPMENT_LEARNER_ID } from "@/lib/config"
import type {
  Course,
  CourseLessonStatus,
  CourseProgress,
  Lesson,
  Skill,
  Unit,
  UnitProgress,
  UserStats,
} from "@/types/api"
import { TopNav } from "./top-nav"
import { ErrorState } from "./error-state"
import { DashboardSkeleton } from "./loading-skeleton"

interface SkillWithLessons {
  skill: Skill
  lessons: Lesson[]
}

interface UnitWithContent {
  unit: Unit
  progress: UnitProgress
  skills: SkillWithLessons[]
}

export function CourseLearningPath({ courseId }: { courseId: number }) {
  const [course, setCourse] = useState<Course | null>(null)
  const [courseProgress, setCourseProgress] =
    useState<CourseProgress | null>(null)
  const [lessonStatuses, setLessonStatuses] = useState<
    Record<number, CourseLessonStatus>
  >({})
  const [unitContent, setUnitContent] = useState<UnitWithContent[]>([])
  const [stats, setStats] = useState<UserStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [starting, setStarting] = useState(false)
  const [error, setError] = useState("")
  const [retryKey, setRetryKey] = useState(0)

  const load = useCallback(async () => {
    setLoading(true)
    setError("")
    try {
      const [courseResult, progressResult, units, lessonList, statsResult] =
        await Promise.all([
          api.getCourse(courseId),
          api.getCourseProgress(DEVELOPMENT_LEARNER_ID, courseId),
          api.getUnits(courseId),
          api.getCourseLessons(DEVELOPMENT_LEARNER_ID, courseId),
          api.getUserStats(DEVELOPMENT_LEARNER_ID).catch(() => null),
        ])

      const unitResults = await Promise.all(
        units.map(async (unit) => {
          const [progress, skills] = await Promise.all([
            api.getUnitProgress(DEVELOPMENT_LEARNER_ID, unit.id),
            api.getSkills(unit.id),
          ])
          const skillsWithLessons = await Promise.all(
            skills.map(async (skill) => ({
              skill,
              lessons: await api.getLessons(skill.id),
            })),
          )
          return { unit, progress, skills: skillsWithLessons }
        }),
      )

      setCourse(courseResult)
      setCourseProgress(progressResult)
      setStats(statsResult)
      setUnitContent(unitResults)
      setLessonStatuses(
        Object.fromEntries(
          lessonList.lessons.map((lesson) => [lesson.lesson_id, lesson]),
        ),
      )
    } catch (loadError) {
      setError(
        loadError instanceof Error
          ? loadError.message
          : "The course learning path could not be loaded.",
      )
    } finally {
      setLoading(false)
    }
  }, [courseId])

  useEffect(() => {
    const timer = window.setTimeout(() => {
      void load()
    }, 0)
    return () => window.clearTimeout(timer)
  }, [load, retryKey])

  async function handleStart() {
    setStarting(true)
    setError("")
    try {
      await api.startCourse(DEVELOPMENT_LEARNER_ID, courseId)
      await load()
      setStarting(false)
    } catch (startError) {
      setError(
        startError instanceof Error
          ? startError.message
          : "The course could not be started.",
      )
      setStarting(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-[#f7fbff]">
        <TopNav course={course ?? undefined} stats={stats} />
        <DashboardSkeleton />
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-[#f7fbff]">
        <TopNav course={course ?? undefined} stats={stats} />
        <ErrorState
          message={error}
          onRetry={() => setRetryKey((key) => key + 1)}
        />
      </div>
    )
  }

  if (!course || !courseProgress) return null

  return (
    <div className="min-h-screen bg-[#f7fbff]">
      <TopNav course={course} stats={stats} />
      <main className="mx-auto max-w-5xl px-4 py-7 sm:px-6 sm:py-10">
        <Link
          href="/"
          className="inline-flex items-center gap-2 rounded-lg text-sm font-black text-slate-500 transition hover:text-slate-900"
        >
          <ArrowLeft className="size-4" />
          All courses
        </Link>

        <motion.section
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="mt-5 overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-[0_10px_30px_rgba(15,23,42,0.06)]"
        >
          <div className="bg-gradient-to-r from-green-600 to-emerald-500 px-6 py-7 text-white sm:px-9">
            <div className="flex flex-col gap-5 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <p className="text-xs font-black uppercase tracking-[0.18em] text-green-100">
                  {course.source_language} → {course.target_language}
                </p>
                <h1 className="mt-2 text-3xl font-black sm:text-4xl">
                  {course.title}
                </h1>
                <p className="mt-3 max-w-xl text-sm leading-6 text-green-50">
                  {course.description ?? "Build practical language skills step by step."}
                </p>
              </div>
              <button
                type="button"
                onClick={handleStart}
                disabled={starting}
                className="shrink-0 rounded-xl bg-white px-5 py-3 text-sm font-black text-green-700 shadow-[0_4px_0_#bbf7d0] transition hover:-translate-y-0.5 disabled:cursor-wait disabled:opacity-70"
              >
                {starting
                  ? "Starting..."
                  : courseProgress.started
                    ? "Continue Learning"
                    : "Start Learning"}
              </button>
            </div>
          </div>
          <div className="px-6 py-5 sm:px-9">
            <div className="flex items-center justify-between text-sm">
              <span className="font-black text-slate-700">Course progress</span>
              <span className="font-black text-green-700">
                {courseProgress.completed_lessons} / {courseProgress.total_lessons} lessons
              </span>
            </div>
            <div className="mt-3 h-3 overflow-hidden rounded-full bg-slate-100">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${courseProgress.completion_percentage}%` }}
                className="h-full rounded-full bg-gradient-to-r from-green-400 to-emerald-600"
              />
            </div>
          </div>
        </motion.section>

        {unitContent.length === 0 ? (
          <div className="mt-8 rounded-3xl border border-dashed border-slate-300 bg-white p-10 text-center">
            <Crown className="mx-auto size-9 text-slate-400" />
            <h2 className="mt-3 font-black text-slate-900">No units available</h2>
          </div>
        ) : (
          <div className="mt-9 space-y-10">
            {unitContent.map(({ unit, progress, skills }, unitIndex) => (
              <section key={unit.id}>
                <div className="mb-5 flex items-end justify-between gap-4">
                  <div>
                    <p className="text-xs font-black uppercase tracking-[0.16em] text-sky-600">
                      Unit {unit.order}
                    </p>
                    <h2 className="mt-1 text-2xl font-black text-slate-900">
                      {unit.title}
                    </h2>
                    {unit.description ? (
                      <p className="mt-1 text-sm text-slate-500">
                        {unit.description}
                      </p>
                    ) : null}
                  </div>
                  <span className="rounded-full bg-slate-100 px-3 py-1.5 text-xs font-black text-slate-600">
                    {progress.completed_skills}/{progress.total_skills} skills
                  </span>
                </div>

                <div className="space-y-5">
                  {skills.map(({ skill, lessons }, skillIndex) => {
                    const skillProgress = progress.skills.find(
                      (item) => item.skill_id === skill.id,
                    )
                    const skillStatus = skillProgress?.status ?? "locked"
                    const yOffset =
                      (unitIndex + skillIndex) % 2 === 0 ? "0" : "12px"

                    return (
                      <motion.article
                        key={skill.id}
                        initial={{ opacity: 0, y: 12 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: skillIndex * 0.05 }}
                        className={`relative rounded-3xl border p-5 sm:p-6 ${
                          skillStatus === "completed"
                            ? "border-green-200 bg-green-50/60"
                            : skillStatus === "available"
                              ? "border-sky-200 bg-white shadow-[0_10px_30px_rgba(14,165,233,0.08)]"
                              : "border-slate-200 bg-slate-50/80"
                        }`}
                      >
                        <div className="mb-4 flex items-center justify-between gap-3">
                          <div>
                            <p className="text-xs font-black uppercase tracking-wider text-slate-400">
                              Skill
                            </p>
                            <h3 className="mt-1 text-lg font-black text-slate-900">
                              {skill.title}
                            </h3>
                          </div>
                          <span
                            className={`rounded-full px-3 py-1.5 text-xs font-black ${
                              skillStatus === "completed"
                                ? "bg-green-100 text-green-700"
                                : skillStatus === "available"
                                  ? "bg-sky-100 text-sky-700"
                                  : "bg-slate-200 text-slate-500"
                            }`}
                          >
                            {skillStatus}
                          </span>
                        </div>

                        {lessons.length === 0 ? (
                          <p className="rounded-2xl bg-white/70 p-4 text-sm text-slate-500">
                            No lessons in this skill.
                          </p>
                        ) : (
                          <div className="flex flex-wrap items-center gap-4 sm:gap-6">
                            {lessons.map((lesson) => {
                              const status =
                                lessonStatuses[lesson.id]?.status ?? "locked"
                              const completed = status === "completed"
                              const available = status === "available"
                              const lessonButton = (
                                <motion.div
                                  whileHover={
                                    !available && !completed
                                      ? undefined
                                      : { y: -3 }
                                  }
                                  style={{ marginTop: yOffset }}
                                  className="group flex flex-col items-center"
                                >
                                  <span
                                    className={`grid size-16 place-items-center rounded-full border-b-4 transition sm:size-20 ${
                                      completed
                                        ? "border-green-700 bg-green-500 text-white"
                                        : available
                                          ? "border-sky-700 bg-sky-500 text-white shadow-[0_8px_20px_rgba(14,165,233,0.22)]"
                                          : "border-slate-300 bg-slate-200 text-slate-400"
                                    }`}
                                  >
                                    {completed ? (
                                      <Check className="size-7 stroke-[3]" />
                                    ) : status === "locked" ? (
                                      <LockKeyhole className="size-6" />
                                    ) : (
                                      <Play className="size-7 fill-current" />
                                    )}
                                  </span>
                                  <span
                                    className={`mt-2 max-w-28 text-center text-xs font-black ${
                                      status === "locked"
                                        ? "text-slate-400"
                                        : "text-slate-700"
                                    }`}
                                  >
                                    {lesson.title}
                                  </span>
                                </motion.div>
                              )

                              if (status === "locked") {
                                return (
                                  <div
                                    key={lesson.id}
                                    aria-label={`${lesson.title}, locked`}
                                    title="Complete the earlier lesson first"
                                  >
                                    {lessonButton}
                                  </div>
                                )
                              }

                              return (
                                <Link
                                  key={lesson.id}
                                  href={`/lesson/${lesson.id}`}
                                  aria-label={
                                    completed
                                      ? `Review ${lesson.title}`
                                      : `Start ${lesson.title}`
                                  }
                                  className="rounded-full focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-sky-600"
                                >
                                  {lessonButton}
                                </Link>
                              )
                            })}
                          </div>
                        )}
                      </motion.article>
                    )
                  })}
                </div>
              </section>
            ))}
          </div>
        )}
      </main>
    </div>
  )
}
