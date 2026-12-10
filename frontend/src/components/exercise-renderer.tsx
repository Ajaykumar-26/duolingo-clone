"use client"

import { Check, RotateCcw } from "lucide-react"
import { useEffect, useState } from "react"
import type { Exercise, ExerciseAnswer } from "@/types/api"
import { useLessonStore } from "@/stores/lesson-store"

interface ExerciseRendererProps {
  exercise: Exercise
  disabled: boolean
  onAnswerChange: (answer: ExerciseAnswer | null) => void
}

function optionStrings(options: Exercise["options"]): string[] {
  if (!Array.isArray(options)) return []
  return options.map((option) => String(option))
}

export function ExerciseRenderer({
  exercise,
  disabled,
  onAnswerChange,
}: ExerciseRendererProps) {
  const {
    selectedAnswer,
    wordAnswer,
    matchingAnswer,
    resetExerciseAnswer,
    setSelectedAnswer,
    setWordAnswer,
  } = useLessonStore()

  useEffect(() => {
    resetExerciseAnswer()
  }, [exercise.id, resetExerciseAnswer])

  useEffect(() => {
    if (exercise.exercise_type === "word_bank") {
      onAnswerChange(wordAnswer.length > 0 ? wordAnswer : null)
      return
    }
    if (exercise.exercise_type === "matching_pairs") {
      const pairCount = exercise.options
        ? Object.keys(exercise.options).length
        : 0
      onAnswerChange(
        Object.keys(matchingAnswer).length === pairCount
          ? matchingAnswer
          : null,
      )
      return
    }
    onAnswerChange(selectedAnswer || null)
  }, [
    exercise,
    matchingAnswer,
    onAnswerChange,
    selectedAnswer,
    wordAnswer,
  ])

  if (
    exercise.exercise_type === "multiple_choice" ||
    exercise.exercise_type === "fill_in_the_blank"
  ) {
    const options = optionStrings(exercise.options)
    return (
      <div className="grid gap-3 sm:grid-cols-2">
        {options.map((option) => (
          <button
            key={option}
            type="button"
            disabled={disabled}
            onClick={() => setSelectedAnswer(option)}
            aria-pressed={selectedAnswer === option}
            className={`rounded-2xl border-2 px-4 py-4 text-center text-base font-black transition focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sky-600 disabled:cursor-not-allowed ${
              selectedAnswer === option
                ? "border-sky-500 bg-sky-50 text-sky-700"
                : "border-slate-200 bg-white text-slate-700 hover:border-sky-300"
            }`}
          >
            {option}
          </button>
        ))}
      </div>
    )
  }

  if (
    exercise.exercise_type === "translation" ||
    exercise.exercise_type === "type_answer"
  ) {
    return (
      <div>
        <label
          htmlFor="typed-answer"
          className="mb-2 block text-sm font-black text-slate-600"
        >
          Your answer
        </label>
        <input
          id="typed-answer"
          type="text"
          value={selectedAnswer}
          disabled={disabled}
          onChange={(event) => setSelectedAnswer(event.target.value)}
          placeholder="Type the English meaning"
          autoComplete="off"
          className="w-full rounded-2xl border-2 border-slate-200 px-5 py-4 text-lg font-bold text-slate-900 outline-none transition focus:border-sky-500 focus:ring-4 focus:ring-sky-100 disabled:bg-slate-100"
        />
      </div>
    )
  }

  if (exercise.exercise_type === "word_bank") {
    const available = optionStrings(exercise.options)
    return (
      <div>
        <div className="mb-5 min-h-20 rounded-2xl border-2 border-dashed border-slate-300 bg-slate-50 p-3">
          {wordAnswer.length === 0 ? (
            <p className="py-4 text-center text-sm font-bold text-slate-400">
              Select words to build your answer
            </p>
          ) : (
            <div className="flex flex-wrap gap-2">
              {wordAnswer.map((word, index) => (
                <button
                  key={`${word}-${index}`}
                  type="button"
                  disabled={disabled}
                  onClick={() =>
                    setWordAnswer(
                      wordAnswer.filter((_, wordIndex) => wordIndex !== index),
                    )
                  }
                  className="rounded-xl border-b-4 border-slate-300 bg-white px-3 py-2 text-sm font-black text-slate-700"
                  aria-label={`Remove ${word}`}
                >
                  {word}
                </button>
              ))}
            </div>
          )}
        </div>
        <div className="flex flex-wrap gap-2">
          {available.map((word, index) => (
            <button
              key={`${word}-${index}`}
              type="button"
              disabled={disabled}
              onClick={() => setWordAnswer([...wordAnswer, word])}
              className="rounded-xl border-b-4 border-slate-300 bg-white px-4 py-3 text-sm font-black text-slate-700 transition hover:-translate-y-0.5"
            >
              {word}
            </button>
          ))}
        </div>
        {wordAnswer.length > 0 ? (
          <button
            type="button"
            disabled={disabled}
            onClick={() => setWordAnswer([])}
            className="mt-4 inline-flex items-center gap-2 text-sm font-black text-slate-500"
          >
            <RotateCcw className="size-4" />
            Clear answer
          </button>
        ) : null}
      </div>
    )
  }

  if (exercise.exercise_type === "matching_pairs") {
    return (
      <MatchingPairsExercise
        exercise={exercise}
        disabled={disabled}
      />
    )
  }

  return null
}

function MatchingPairsExercise({
  exercise,
  disabled,
}: {
  exercise: Exercise
  disabled: boolean
}) {
  const {
    matchingAnswer,
    setMatchingAnswer,
  } = useLessonStore()
  const [selectedLeft, setSelectedLeft] = useState("")

  if (
    !exercise.options ||
    typeof exercise.options !== "object" ||
    Array.isArray(exercise.options)
  ) {
    return (
      <p className="rounded-2xl bg-slate-100 p-4 text-sm text-slate-500">
        Pairing options are unavailable.
      </p>
    )
  }

  const pairs = exercise.options as Record<string, unknown>
  const leftItems = Object.keys(pairs)
  const rightItems = Array.from(
    new Set(Object.values(pairs).map((value) => String(value))),
  )

  function selectRight(right: string) {
    if (!selectedLeft) return
    setMatchingAnswer({
      ...matchingAnswer,
      [selectedLeft]: right,
    })
    setSelectedLeft("")
  }

  function retryPair(left: string) {
    const updated = { ...matchingAnswer }
    delete updated[left]
    setMatchingAnswer(updated)
  }

  return (
    <div className="grid grid-cols-2 gap-3 sm:gap-5">
      <div className="space-y-3">
        {leftItems.map((left) => {
          const matched = Object.prototype.hasOwnProperty.call(
            matchingAnswer,
            left,
          )
          return (
            <button
              key={left}
              type="button"
              disabled={disabled}
              onClick={() =>
                matched ? retryPair(left) : setSelectedLeft(left)
              }
              aria-pressed={selectedLeft === left || matched}
              className={`w-full rounded-xl border-2 px-3 py-3 text-sm font-black transition ${
                matched
                  ? "border-green-400 bg-green-50 text-green-700"
                  : selectedLeft === left
                    ? "border-sky-500 bg-sky-50 text-sky-700"
                    : "border-slate-200 bg-white text-slate-700"
              }`}
            >
              <span className="flex items-center justify-center gap-2">
                {matched ? <Check className="size-4" /> : null}
                {left}
              </span>
            </button>
          )
        })}
      </div>
      <div className="space-y-3">
        {rightItems.map((right) => (
          <button
            key={right}
            type="button"
            disabled={disabled}
            onClick={() => selectRight(right)}
            className={`w-full rounded-xl border-2 px-3 py-3 text-sm font-black transition ${
              Object.values(matchingAnswer).includes(right)
                ? "border-green-400 bg-green-50 text-green-700"
                : "border-slate-200 bg-white text-slate-700"
            }`}
          >
            {right}
          </button>
        ))}
      </div>
    </div>
  )
}
