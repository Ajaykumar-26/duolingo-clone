export interface Course {
  id: number
  title: string
  description: string | null
  source_language: string
  target_language: string
  is_active: boolean
}

export interface Unit {
  id: number
  title: string
  description: string | null
  order: number
  course_id: number
}

export interface Skill {
  id: number
  title: string
  description: string | null
  order: number
  unit_id: number
}

export interface Lesson {
  id: number
  title: string
  order: number
  skill_id: number
}

export interface CourseProgress {
  course_id: number
  started: boolean
  started_at: string | null
  completed_lessons: number
  total_lessons: number
  completion_percentage: number
  status: string
}

export interface SkillProgressItem {
  skill_id: number
  title: string
  status: "locked" | "available" | "completed"
  completed_lessons: number
  total_lessons: number
  completion_percentage: number
  unlocked_at: string | null
}

export interface UnitProgress {
  unit_id: number
  completed_skills: number
  total_skills: number
  completion_percentage: number
  completed_lessons: number
  total_lessons: number
  skills: SkillProgressItem[]
}

export interface CourseLessonStatus {
  lesson_id: number
  title: string
  status: "locked" | "available" | "completed"
  completed_at: string | null
}

export interface CourseLessonList {
  course_id: number
  lessons: CourseLessonStatus[]
}

export interface UserStats {
  xp: number
  hearts: number
  current_streak: number
  total_completed_lessons: number
  gems: number
  longest_streak: number
  last_activity_date: string | null
  daily_goal: number
  hearts_updated_at: string | null
}

export type ExerciseType =
  | "multiple_choice"
  | "translation"
  | "word_bank"
  | "fill_in_the_blank"
  | "matching_pairs"
  | "type_answer"

export interface Exercise {
  id: number
  question: string
  exercise_type: ExerciseType
  options: unknown[] | Record<string, unknown> | null
  explanation: string | null
  order: number
  lesson_id: number
}

export type ExerciseAnswer = string | string[] | Record<string, string>

export interface ExerciseSubmissionRequest {
  exercise_id: number
  answer: ExerciseAnswer
}

export interface ExerciseSubmissionResponse {
  is_correct: boolean
  exercise_id: number
  feedback: string
  explanation: string | null
  current_hearts: number
  lesson_completed: boolean
  completed_exercises: number
  total_exercises: number
  awarded_xp: number
  total_xp: number
  next_lesson_id: number | null
  next_unlocked_skill_id: number | null
  unlocked_achievements: string[]
}

export interface DailyGoal {
  target_xp: number
  today_xp: number
  completion_percentage: number
  goal_completed: boolean
  activity_date: string
}

export interface HeartStatus {
  hearts: number
  max_hearts: number
  recovery_interval_minutes: number
  next_heart_at: string | null
}

export interface LeaderboardEntry {
  rank: number
  user_id: number
  username: string
  xp: number
}

export interface Achievement {
  code: string
  name: string
  description: string
  unlocked: boolean
  earned_at: string | null
}

export interface Profile {
  user_id: number
  username: string
  xp: number
  hearts: number
  current_streak: number
  longest_streak: number
  total_completed_lessons: number
  today_xp: number
  daily_goal: number
  daily_goal_percentage: number
  course_completion_percentage: number
  completed_lessons: number
  total_lessons: number
  achievements: Achievement[]
}
