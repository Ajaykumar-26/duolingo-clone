"use client"

import Link from "next/link"
import { motion } from "framer-motion"
import {
  CheckCircle2,
  Heart,
  PartyPopper,
  X,
  XCircle,
} from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { api, ApiError } from "@/lib/api"
import { DEVELOPMENT_LEARNER_ID } from "@/lib/config"
import { useLessonStore } from "@/stores/lesson-store"
import type {
  Exercise,
  ExerciseAnswer,
  ExerciseSubmissionResponse,
  Lesson,
  UserStats,
} from "@/types/api"
import { ExerciseRenderer } from "./exercise-renderer"
import { ErrorState } from "./error-state"
import { DashboardSkeleton } from "./loading-skeleton"

interface LessonPlayerProps {
  lessonId: number
}

export function LessonPlayer({ lessonId }: LessonPlayerProps) {
  const [lesson, setLesson] = useState<Lesson | null>(null)
  const [exercises, setExercises] = useState<Exercise[]>([])
  const [exerciseIndex, setExerciseIndex] = useState(0)
  const [answer, setAnswer] = useState<ExerciseAnswer | null>(null)
  const [submission, setSubmission] =
    useState<ExerciseSubmissionResponse | null>(null)
  const [stats, setStats] = useState<UserStats | null>(null)
  const [courseId, setCourseId] = useState<number | null>(null)
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState("")
  const [retryKey, setRetryKey] = useState(0)
  const resetExerciseAnswer = useLessonStore(
    (state) => state.resetExerciseAnswer,
  )

  const loadLesson = useCallback(async () => {
    setLoading(true)
    setError("")
    try {
      const [lessonResult, exerciseResult, statsResult] = await Promise.all([
        api.getLesson(lessonId),
        api.getLessonExercises(lessonId),
        api.getUserStats(DEVELOPMENT_LEARNER_ID).catch(() => null),
      ])

      let resolvedCourseId: number | null = null
      try {
        const skill = await api.getSkill(lessonResult.skill_id)
        const unit = await api.getUnit(skill.unit_id)
        resolvedCourseId = unit.course_id
      } catch {
        resolvedCourseId = null
      }

      setLesson(lessonResult)
      setExercises(exerciseResult)
      setStats(statsResult)
      setCourseId(resolvedCourseId)
      setExerciseIndex(0)
      setSubmission(null)
      resetExerciseAnswer()
    } catch (loadError) {
      setError(
        loadError instanceof Error
          ? loadError.message
          : "The lesson could not be loaded.",
      )
    } finally {
      setLoading(false)
    }
  }, [lessonId, resetExerciseAnswer])

  useEffect(() => {
    const timer = window.setTimeout(() => {
      void loadLesson()
    }, 0)
    return () => window.clearTimeout(timer)
  }, [loadLesson, retryKey])

  const exercise = exercises[exerciseIndex]
  const hearts = submission?.current_hearts ?? stats?.hearts ?? null
  const progress =
    exercises.length > 0
      ? ((exerciseIndex + 1) / exercises.length) * 100
      : 0

  async function submitAnswer() {
    if (!exercise || !answer || submitting) return
    setSubmitting(true)
    setError("")

    try {
      const response = await api.submitExercise(
        DEVELOPMENT_LEARNER_ID,
        lessonId,
        {
          exercise_id: exercise.id,
          answer,
        },
      )
      setSubmission(response)
      setStats((current) =>
        current
          ? {
              ...current,
              hearts: response.current_hearts,
              xp: response.total_xp,
            }
          : current,
      )
    } catch (submitError) {
      if (submitError instanceof ApiError && submitError.status === 409) {
        setError(
          submitError.message ||
            "This lesson cannot continue right now. Your course or heart state may need attention.",
        )
      } else {
        setError(
          submitError instanceof Error
            ? submitError.message
            : "The answer could not be submitted. Please try again.",
        )
      }
    } finally {
      setSubmitting(false)
    }
  }

  function continueAfterFeedback() {
    if (!submission) return
    if (!submission.is_correct) {
      setSubmission(null)
      resetExerciseAnswer()
      setAnswer(null)
      return
    }
    if (submission.lesson_completed) return

    if (exerciseIndex + 1 < exercises.length) {
      setExerciseIndex((index) => index + 1)
      setSubmission(null)
      setAnswer(null)
      resetExerciseAnswer()
    }
  }

  function closeLesson() {
    if (window.confirm("Leave this lesson? Your progress remains saved.")) {
      window.location.href = courseId
        ? `/course/${courseId}`
        : "/"
    }
  }

  if (loading) {
    return <DashboardSkeleton />
  }

  if (error && !submission) {
    return (
      <div className="min-h-screen bg-[#f7fbff]">
        <ErrorState
          message={error}
          onRetry={() => setRetryKey((key) => key + 1)}
        />
      </div>
    )
  }

  if (!lesson) return null

  if (exercises.length === 0) {
    return (
      <div className="grid min-h-screen place-items-center bg-[#f7fbff] px-4">
        <div className="max-w-md rounded-3xl border border-slate-200 bg-white p-8 text-center shadow">
          <h1 className="text-2xl font-black text-slate-900">
            No exercises available
          </h1>
          <p className="mt-3 text-sm text-slate-500">
            This lesson does not contain any exercises yet.
          </p>
          <Link
            href={courseId ? `/course/${courseId}` : "/"}
            className="mt-6 inline-flex rounded-xl bg-green-500 px-5 py-3 text-sm font-black text-white"
          >
            Back to learning path
          </Link>
        </div>
      </div>
    )
  }

  if (submission?.lesson_completed) {
    return (
      <LessonCompletion
        lessonTitle={lesson.title}
        submission={submission}
        courseId={courseId}
      />
    )
  }

  return (
    <div className="min-h-screen bg-[#f7fbff]">
      <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/95 px-3 py-3 backdrop-blur sm:px-6">
        <div className="mx-auto flex max-w-5xl items-center gap-3">
          <button
            type="button"
            onClick={closeLesson}
            className="grid size-10 shrink-0 place-items-center rounded-full text-slate-500 transition hover:bg-slate-100"
            aria-label="Close lesson"
          >
            <X className="size-5" />
          </button>
          <div className="h-3 flex-1 overflow-hidden rounded-full bg-slate-100">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${progress}%` }}
              className="h-full rounded-full bg-green-500"
            />
          </div>
          <div className="flex min-w-16 items-center justify-end gap-1.5 font-black text-rose-500">
            <Heart className="size-5 fill-current" />
            <span>{hearts ?? "—"}</span>
          </div>
        </div>
      </header>

      <main className="mx-auto flex min-h-[calc(100vh-9.5rem)] max-w-3xl flex-col px-4 pb-36 pt-8 sm:px-6">
        <motion.div
          key={exercise.id}
          initial={{ opacity: 0, x: 12 }}
          animate={{ opacity: 1, x: 0 }}
          className="flex-1"
        >
          <p className="text-xs font-black uppercase tracking-[0.16em] text-sky-600">
            Exercise {exerciseIndex + 1} of {exercises.length}
          </p>
          <h1 className="mt-3 text-2xl font-black leading-snug text-slate-900 sm:text-3xl">
            {exercise.question}
          </h1>

          <div className="mt-8">
            <ExerciseRenderer
              exercise={exercise}
              disabled={submitting || submission !== null}
              onAnswerChange={setAnswer}
            />
          </div>
        </motion.div>
      </main>

      {submission ? (
        <AnswerFeedback
          submission={submission}
          onContinue={continueAfterFeedback}
        />
      ) : (
        <div className="fixed inset-x-0 bottom-0 border-t border-slate-200 bg-white px-4 py-4">
          <div className="mx-auto max-w-3xl">
            {error ? (
              <p
                role="alert"
                className="mb-3 rounded-xl bg-red-50 px-4 py-2 text-sm font-bold text-red-700"
              >
                {error}
              </p>
            ) : null}
            <button
              type="button"
              disabled={!answer || submitting || hearts === 0}
              onClick={submitAnswer}
              className="w-full rounded-xl border-b-4 border-green-700 bg-green-500 px-5 py-3.5 text-sm font-black text-white transition hover:bg-green-400 disabled:border-slate-200 disabled:bg-slate-200 disabled:text-slate-400"
            >
              {submitting ? "Checking..." : hearts === 0 ? "No hearts remaining" : "Check Answer"}
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

function AnswerFeedback({
  submission,
  onContinue,
}: {
  submission: ExerciseSubmissionResponse
  onContinue: () => void
}) {
  const correct = submission.is_correct
  return (
    <div
      role="status"
      className={`fixed inset-x-0 bottom-0 border-t px-4 py-4 ${
        correct
          ? "border-green-200 bg-green-50"
          : "border-red-200 bg-red-50"
      }`}
    >
      <div className="mx-auto flex max-w-3xl flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-start gap-3">
          {correct ? (
            <CheckCircle2 className="mt-0.5 size-7 shrink-0 text-green-600" />
          ) : (
            <XCircle className="mt-0.5 size-7 shrink-0 text-red-600" />
          )}
          <div>
            <p
              className={`font-black ${
                correct ? "text-green-800" : "text-red-800"
              }`}
            >
              {submission.feedback}
            </p>
            {submission.explanation ? (
              <p className="mt-1 text-sm text-slate-600">
                {submission.explanation}
              </p>
            ) : null}
          </div>
        </div>
        <button
          type="button"
          onClick={onContinue}
          className={`shrink-0 rounded-xl border-b-4 px-6 py-3 text-sm font-black ${
            correct
              ? "border-green-700 bg-green-500 text-white"
              : "border-red-700 bg-red-500 text-white"
          }`}
        >
          Continue
        </button>
      </div>
    </div>
  )
}

function LessonCompletion({
  lessonTitle,
  submission,
  courseId,
}: {
  lessonTitle: string
  submission: ExerciseSubmissionResponse
  courseId: number | null
}) {
  return (
    <div className="grid min-h-screen place-items-center overflow-hidden bg-gradient-to-b from-green-50 to-white px-4 py-10">
      <motion.section
        initial={{ opacity: 0, scale: 0.94 }}
        animate={{ opacity: 1, scale: 1 }}
        className="w-full max-w-lg rounded-3xl border border-green-100 bg-white p-7 text-center shadow-[0_20px_50px_rgba(22,163,74,0.14)] sm:p-10"
      >
        <motion.div
          initial={{ rotate: -12, scale: 0 }}
          animate={{ rotate: 0, scale: 1 }}
          transition={{ type: "spring", stiffness: 180, delay: 0.1 }}
          className="mx-auto grid size-24 place-items-center rounded-full bg-green-100 text-green-600"
        >
          <PartyPopper className="size-12" />
        </motion.div>
        <p className="mt-6 text-xs font-black uppercase tracking-[0.18em] text-green-600">
          Lesson complete
        </p>
        <h1 className="mt-2 text-3xl font-black text-slate-900">
          {lessonTitle}
        </h1>
        <div className="mt-7 grid grid-cols-3 gap-3">
          <StatBox label="XP earned" value={`+${submission.awarded_xp}`} />
          <StatBox label="Total XP" value={String(submission.total_xp)} />
          <StatBox label="Hearts" value={String(submission.current_hearts)} />
        </div>
        <p className="mt-5 text-sm font-bold text-slate-500">
          {submission.completed_exercises} / {submission.total_exercises} exercises completed
        </p>
        {submission.unlocked_achievements.length > 0 ? (
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-5 rounded-2xl border border-amber-200 bg-amber-50 px-4 py-3"
          >
            <p className="text-xs font-black uppercase tracking-wider text-amber-700">
              Achievement unlocked
            </p>
            <p className="mt-1 font-black text-slate-900">
              {submission.unlocked_achievements.join(", ")}
            </p>
          </motion.div>
        ) : null}
        <div className="mt-7 flex flex-col gap-3 sm:flex-row">
          {submission.next_lesson_id ? (
            <Link
              href={`/lesson/${submission.next_lesson_id}`}
              className="flex-1 rounded-xl border-b-4 border-green-700 bg-green-500 px-5 py-3 text-sm font-black text-white"
            >
              Continue to next lesson
            </Link>
          ) : (
            <Link
              href={courseId ? `/course/${courseId}` : "/"}
              className="flex-1 rounded-xl border-b-4 border-green-700 bg-green-500 px-5 py-3 text-sm font-black text-white"
            >
              Continue Learning
            </Link>
          )}
          <Link
            href={courseId ? `/course/${courseId}` : "/"}
            className="flex-1 rounded-xl border-2 border-slate-200 px-5 py-3 text-sm font-black text-slate-700"
          >
            Back to Learning Path
          </Link>
        </div>
      </motion.section>
    </div>
  )
}

function StatBox({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl bg-slate-50 px-2 py-4">
      <p className="text-lg font-black text-slate-900">{value}</p>
      <p className="mt-1 text-xs font-bold text-slate-500">{label}</p>
    </div>
  )
}
