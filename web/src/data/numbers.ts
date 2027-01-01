/** Three decimals, as in the tables of evaluate.py. "cut" never makes a value look better than it is. */
export function three(number: number, way: "cut" | "down" | "up" = "cut"): string {
  const round = { cut: Math.trunc, down: Math.floor, up: Math.ceil }[way];
  // The file holds at most 6 decimals. Whole millionths leave no room for an error in the last digit.
  const thousandths = round(Math.round(number * 1e6) / 1000);
  return (thousandths / 1000).toFixed(3).replace("-", "\u2212");
}

/** The range may only get wider. */
export function range(low: number, high: number): string {
  return `${three(low, "down")} to ${three(high, "up")}`;
}

/** "2027-01-01" as "1 January 2027", without the time zone of the visitor. */
export function day(date: string): string {
  return new Date(`${date}T00:00:00Z`).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  });
}
