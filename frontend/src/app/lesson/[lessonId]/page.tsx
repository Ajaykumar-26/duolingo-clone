import { Suspense } from "react"
import { LessonPlayer } from "@/components/lesson-player"

async function LessonRoute({
  params,
}: {
  params: Promise<{ lessonId: string }>
}) {
  const { lessonId } = await params
  const parsedLessonId = Number(lessonId)

  if (!Number.isInteger(parsedLessonId) || parsedLessonId < 1) {
    return (
      <div className="grid min-h-screen place-items-center bg-[#f7fbff] px-4">
        <p className="rounded-2xl bg-white px-5 py-4 font-bold text-slate-700 shadow">
          This lesson link is invalid.
        </p>
      </div>
    )
  }

  return <LessonPlayer lessonId={parsedLessonId} />
}

export default function LessonPage({
  params,
}: {
  params: Promise<{ lessonId: string }>
}) {
  return (
    <Suspense fallback={<div className="min-h-screen bg-[#f7fbff]" />}>
      <LessonRoute params={params} />
    </Suspense>
  )
}
