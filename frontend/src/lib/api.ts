import { API_BASE_URL } from "./config"
import type {
  Course,
  CourseLessonList,
  CourseProgress,
  Lesson,
  Skill,
  Unit,
  UnitProgress,
  UserStats,
  Exercise,
  ExerciseSubmissionRequest,
  ExerciseSubmissionResponse,
  DailyGoal,
  HeartStatus,
  LeaderboardEntry,
  Profile,
} from "@/types/api"

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status?: number,
  ) {
    super(message)
    this.name = "ApiError"
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  if (!API_BASE_URL) {
    throw new ApiError(
      "NEXT_PUBLIC_API_BASE_URL is required in production.",
    )
  }

  let response: Response

  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...init?.headers,
      },
      cache: "no-store",
    })
  } catch {
    throw new ApiError(
      "Could not reach the learning server. Make sure the backend is running.",
    )
  }

  if (!response.ok) {
    let detail = `Request failed with status ${response.status}`
    try {
      const body = (await response.json()) as { detail?: string }
      if (body.detail) detail = body.detail
    } catch {
      // Keep the status-based fallback.
    }
    throw new ApiError(detail, response.status)
  }

  if (response.status === 204) return undefined as T
  return (await response.json()) as T
}

export const api = {
  getCourses: () => request<Course[]>("/courses"),
  getCourse: (courseId: number) =>
    request<Course>(`/courses/${courseId}`),
  getUnits: (courseId: number) =>
    request<Unit[]>(`/courses/${courseId}/units`),
  getSkills: (unitId: number) =>
    request<Skill[]>(`/units/${unitId}/skills`),
  getLessons: (skillId: number) =>
    request<Lesson[]>(`/skills/${skillId}/lessons`),
  getLesson: (lessonId: number) =>
    request<Lesson>(`/lessons/${lessonId}`),
  getLessonExercises: (lessonId: number) =>
    request<Exercise[]>(`/lessons/${lessonId}/exercises`),
  getSkill: (skillId: number) =>
    request<Skill>(`/skills/${skillId}`),
  getUnit: (unitId: number) =>
    request<Unit>(`/units/${unitId}`),
  getCourseProgress: (userId: number, courseId: number) =>
    request<CourseProgress>(
      `/users/${userId}/courses/${courseId}/progress`,
    ),
  getUnitProgress: (userId: number, unitId: number) =>
    request<UnitProgress>(
      `/users/${userId}/units/${unitId}/progress`,
    ),
  getCourseLessons: (userId: number, courseId: number) =>
    request<CourseLessonList>(
      `/users/${userId}/courses/${courseId}/lessons`,
    ),
  startCourse: (userId: number, courseId: number) =>
    request<CourseProgress>(
      `/users/${userId}/courses/${courseId}/start`,
      { method: "POST" },
    ),
  getUserStats: (userId: number) =>
    request<UserStats>(`/users/${userId}/stats`),
  submitExercise: (
    userId: number,
    lessonId: number,
    submission: ExerciseSubmissionRequest,
  ) =>
    request<ExerciseSubmissionResponse>(
      `/users/${userId}/lessons/${lessonId}/submit`,
      {
        method: "POST",
        body: JSON.stringify(submission),
      },
    ),
  getDailyGoal: (userId: number) =>
    request<DailyGoal>(`/users/${userId}/daily-goal`),
  updateDailyGoal: (userId: number, dailyGoal: number) =>
    request<DailyGoal>(`/users/${userId}/daily-goal`, {
      method: "PUT",
      body: JSON.stringify({ daily_goal: dailyGoal }),
    }),
  getHearts: (userId: number) =>
    request<HeartStatus>(`/users/${userId}/hearts`),
  regenerateHearts: (userId: number) =>
    request<HeartStatus>(`/users/${userId}/hearts/regenerate`, {
      method: "POST",
    }),
  getLeaderboard: (limit = 10) =>
    request<LeaderboardEntry[]>(`/leaderboard?limit=${limit}`),
  getProfile: (userId: number) =>
    request<Profile>(`/users/${userId}/profile`),
}
