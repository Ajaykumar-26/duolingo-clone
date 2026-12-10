"use client"

import { create } from "zustand"
import { DEVELOPMENT_LEARNER_ID } from "@/lib/config"

interface LearnerStore {
  learnerId: number
  selectedCourseId: number | null
  setSelectedCourseId: (courseId: number) => void
}

export const useLearnerStore = create<LearnerStore>((set) => ({
  learnerId: DEVELOPMENT_LEARNER_ID,
  selectedCourseId: null,
  setSelectedCourseId: (courseId) =>
    set({ selectedCourseId: courseId }),
}))
