"use client"

import { create } from "zustand"

interface LessonStore {
  selectedAnswer: string
  wordAnswer: string[]
  matchingAnswer: Record<string, string>
  resetExerciseAnswer: () => void
  setSelectedAnswer: (answer: string) => void
  setWordAnswer: (answer: string[]) => void
  setMatchingAnswer: (answer: Record<string, string>) => void
}

export const useLessonStore = create<LessonStore>((set) => ({
  selectedAnswer: "",
  wordAnswer: [],
  matchingAnswer: {},
  resetExerciseAnswer: () =>
    set({
      selectedAnswer: "",
      wordAnswer: [],
      matchingAnswer: {},
    }),
  setSelectedAnswer: (answer) => set({ selectedAnswer: answer }),
  setWordAnswer: (answer) => set({ wordAnswer: answer }),
  setMatchingAnswer: (answer) => set({ matchingAnswer: answer }),
}))
