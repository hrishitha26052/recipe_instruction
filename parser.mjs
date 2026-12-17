const actions = [
  'continue baking', 'remove from heat', 'preheat', 'grind', 'store', 'place',
  'cook', 'cool', 'blend', 'stir', 'heat', 'combine', 'process', 'add', 'pulse',
  'season', 'toss', 'transfer', 'scatter', 'drizzle', 'cover', 'bake', 'remove',
  'serve', 'roast', 'mix', 'chop', 'whisk', 'boil', 'simmer', 'fry', 'pour',
  'slice', 'cut', 'melt', 'drain', 'rinse', 'peel', 'crush', 'fold', 'beat',
  'spread', 'sprinkle', 'prepare', 'put', 'bring', 'whip'
];

const ingredients = [
  'vegetable and lentil mixture', 'potato mixture', 'herb sauce', 'spice mixture',
  'chicken bouillon', 'red wine vinegar', 'cayenne pepper', 'olive oil',
  'lemon juice', 'anise pods', 'peppercorns', 'sea salt', 'paprika', 'cayenne',
  'vegetables', 'tomatoes', 'tomato', 'potatoes', 'potato', 'peppers', 'pepper',
  'celery', 'garlic', 'salt', 'cumin', 'herbs', 'herb', 'vinegar', 'oil', 'water',
  'lentils', 'carrot', 'onion', 'fennel', 'cinnamon', 'cloves', 'coriander',
  'mixture', 'lemon'
];

const utensils = [
  'mortar and pestle', 'immersion blender', 'food processor bowl', 'food processor',
  'sealed container', 'baking dish', 'spice mill', 'stockpot', 'large bowl', 'bowl',
  'oven', 'foil'
];

function escapeRegex(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function findTerms(text, terms) {
  const found = [];
  const occupied = [];
  const ordered = [...terms].sort((a, b) => b.length - a.length);
  for (const term of ordered) {
    const pattern = new RegExp(`\\b${escapeRegex(term)}\\b`, 'gi');
    for (const match of text.matchAll(pattern)) {
      const start = match.index;
      const end = start + match[0].length;
      if (occupied.some(([a, b]) => start < b && end > a)) continue;
      occupied.push([start, end]);
      found.push({ term, start });
    }
  }
  return found.sort((a, b) => a.start - b.start).map(item => item.term);
}

function parseActions(text) {
  const matches = [];
  for (const action of actions) {
    const pattern = new RegExp(`\\b${escapeRegex(action)}\\b`, 'gi');
    for (const match of text.matchAll(pattern)) {
      const start = match.index;
      const prefix = text.slice(0, start).trimEnd();
      // Actions are accepted at the start of a command or after coordination.
      // This avoids treating "to blend" or "cool dark place" as commands.
      if (!prefix || /(?:,|\band)$/i.test(prefix)) matches.push({ action, start });
    }
  }
  matches.sort((a, b) => a.start - b.start || b.action.length - a.action.length);
  const result = [];
  let lastEnd = -1;
  for (const match of matches) {
    if (match.start < lastEnd) continue;
    result.push(match.action);
    lastEnd = match.start + match.action.length;
  }
  return [...new Set(result)];
}

function parseTime(text) {
  const duration = text.match(/\b(\d+(?:\s*(?:to|[-–])\s*\d+)?\s*(?:seconds?|secs?|minutes?|mins?|hours?|hrs?))\b/i);
  if (duration) return duration[1].replace(/\s+/g, ' ').replace(/\s+to\s+/i, '–').replace(/-/g, '–');
  if (/\buntil\s+needed\b/i.test(text)) return 'until needed';
  return null;
}

function parseTemperature(text) {
  const numeric = text.match(/\b(\d+(?:\.\d+)?)\s*(?:(?:degrees?)\s*)?(?:°\s*)?([CF])\b/i);
  if (numeric) return { value: Number(numeric[1]), unit: `°${numeric[2].toUpperCase()}`, qualitative: null };
  for (const phrase of ['medium heat', 'lukewarm', 'cool', 'warm']) {
    if (new RegExp(`\\b${escapeRegex(phrase)}\\b`, 'i').test(text)) {
      return { value: null, unit: null, qualitative: phrase };
    }
  }
  return null;
}

export function parseInstruction(instruction) {
  if (typeof instruction !== 'string' || !instruction.trim()) {
    throw new TypeError('instruction must be a non-empty string');
  }
  const text = instruction.trim();
  return {
    instruction: text,
    action: parseActions(text),
    ingredients: findTerms(text, ingredients),
    utensils: findTerms(text, utensils),
    time: parseTime(text),
    temperature: parseTemperature(text)
  };
}
