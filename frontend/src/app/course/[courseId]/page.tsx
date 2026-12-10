import { Suspense } from "react"
import { CourseLearningPath } from "@/components/course-learning-path"
import { DashboardSkeleton } from "@/components/loading-skeleton"

async function CourseRoute({
  params,
}: {
  params: Promise<{ courseId: string }>
}) {
  const { courseId } = await params
  const parsedCourseId = Number(courseId)

  if (!Number.isInteger(parsedCourseId) || parsedCourseId < 1) {
    return (
      <div className="grid min-h-screen place-items-center bg-[#f7fbff] px-4">
        <p className="rounded-2xl bg-white px-5 py-4 font-bold text-slate-700 shadow">
          This course link is invalid.
        </p>
      </div>
    )
  }

  return <CourseLearningPath courseId={parsedCourseId} />
}

export default function CoursePage({
  params,
}: {
  params: Promise<{ courseId: string }>
}) {
  return (
    <Suspense fallback={<DashboardSkeleton />}>
      <CourseRoute params={params} />
    </Suspense>
  )
}
