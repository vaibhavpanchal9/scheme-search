import type { Method, Question } from "./types.ts";

/** What a bubble of the answer sheet can say about the place of the right scheme. */
export const LEVELS = {
  one: "Place 1",
  five: "Place 2 to 5",
  ten: "Place 6 to 10",
  missed: "Not in the first 10",
} as const;
export type Level = keyof typeof LEVELS;

export function levelOf(place: number | null): Level {
  if (place === null || place > 10) return "missed";
  if (place === 1) return "one";
  return place <= 5 ? "five" : "ten";
}

/** How many questions have the right scheme in the first 5 of this search. */
export function inFirstFive(questions: Question[], method: Method): number {
  return questions.filter(({ methods }) => ["one", "five"].includes(levelOf(methods[method].place))).length;
}

/** In the order of their numbers. In the file the questions that were written again stand at the end. */
export const inOrder = (questions: Question[]) => [...questions].sort((a, b) => numberOf(a) - numberOf(b));

/** "q037" is question 37. */
export const numberOf = (question: Question) => Number(question.id.slice(1));
