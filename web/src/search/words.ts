// How a text becomes words. The same steps in the same order as words() in schemesearch/text.py.

const ACCENTS = /[\u0300-\u036f]/g;
// The comma in 6,000 and in 1,00,000, but not the one in 17,18 or 2019,2020.
const NUMBER_COMMA = /(\d),(?=(?:\d{2,3},)*\d{3}(?!\d))/g;
const WORD = /[a-z0-9]+/g;

/** Runs of a-z and 0-9, without accents, in small letters. "Rs. 6,000" is "rs" and "6000". */
export function words(text: string): string[] {
  const plain = text.normalize("NFD").replace(ACCENTS, "");
  return plain.replace(NUMBER_COMMA, "$1").toLowerCase().match(WORD) ?? [];
}
