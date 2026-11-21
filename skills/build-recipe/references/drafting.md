# Drafting a Crisp recipe

The `save_recipe` and `validate_recipe` tools take a `draft`: JSON whose
fields follow the Crisp format. The tool schema describes every field; this
page covers how research maps onto them.

## Where research goes

| Field | Put here |
| --- | --- |
| `title` | The dish's common name in the recipe's language |
| `summary` | One or two sentences: what the dish is and where it comes from. Give the local name here if it differs from the title |
| `notes` | Three short paragraphs: **Goals** (target texture, flavour, appearance); **Defining characteristics**, each with an inline citation; **Variations**, the documented alternatives and what each changes. Label single-source and contested points as such |
| `attribution` | Every source relied on, as links, then one line: "Researched and drafted with AI assistance; check allergens and food-safety guidance before cooking." |
| `source` | The single reference the method follows most closely, if there is one; otherwise omit it |
| step `note` | A technique tip, with the reason it works (for example, "start in a cold pan so the fat renders before the meat browns") |
| `license` | Omit (it defaults to `NONE`) unless the user chooses a license. Never copy a source's license onto your own text |

Prose fields (`summary`, `notes`, `attribution`, step `text` and `note`) are
plain text:

- A blank line starts a new paragraph.
- `[text](https://…)` makes a link.
- Other markup is refused, including `**bold**` and backticks.

## Ingredients and steps

- **`ref`.** Give each ingredient a `ref` (1, 2, 3, …) that is unique among
  the ingredients. Steps point at ingredients by `ref` in their
  `ingredients` list, with a `quantity` when the step uses only part of one.
- **`quantity`.** Type amounts as a cook would write them: `400 g`,
  `1 1/2 cup`, `2-3 tbsp`, `~1 tsp`, `to taste`.
  - The unit words that `crisp_status` lists are converted and scaled.
  - Any other word, as in `3 cloves`, is kept as a counted unit.
- **`alt`.** Holds equivalent measures of the same amount. Use it for metric
  and US equivalents (`"quantity": "120 g", "alt": ["1 cup"]`). For baking,
  put weight first.
- **`fixed: true`.** For amounts that must not scale, such as salt for the
  pasta water.
- **`optional: true`.** For ingredients the dish works without.
- **`substitutes`.** Only substitutes a source documents. Put what each one
  changes in the ingredient's `note`.
- **Steps.** Write one action per step, in your own words.
  - Use `timers` for every wait, with `"passive": true` for hands-off waits.
  - Use `heat` for burner settings: `low` through `high`.
  - Use `temperature` with a unit and a `target`: oven, internal, oil, pan,
    or water.
- **Groups.** `ingredient_groups` and `step_groups` name sections; an item's
  `group` is the index of its section.

## Classification

- `cuisine` and `tags`: lowercase slugs (`italian`, `weeknight`).
- `course`, `diet`, `allergens`: use the codes `crisp_status` lists.
  - Declare an allergen only when an ingredient certainly contains it
    (cheese → `milk`, pasta → `gluten`, egg → `eggs`).
  - Claim a diet (`vegetarian`, `gluten-free`) only when every ingredient,
    including the optional ones, satisfies it.
- `best_months`: only when sources tie the dish to a season.

## Example

```json
{
  "language": "en",
  "title": "Spaghetti alla carbonara",
  "summary": "A Roman pasta dressed with egg, hard sheep's-milk cheese, cured pork, and black pepper.",
  "yield": { "amount": "4", "unit_text": "servings" },
  "times": { "prep": "10 min", "cook": "15 min" },
  "ingredients": [
    { "ref": 1, "name": "spaghetti", "quantity": "400 g", "alt": ["14 oz"] },
    { "ref": 2, "name": "guanciale", "quantity": "150 g", "preparation": "cut into strips" },
    { "ref": 3, "name": "egg yolks", "quantity": "4" },
    { "ref": 4, "name": "Pecorino Romano", "quantity": "50 g", "preparation": "finely grated" },
    { "ref": 5, "name": "black pepper", "quantity": "to taste" },
    { "ref": 6, "name": "salt", "quantity": "1 tbsp", "fixed": true, "note": "for the pasta water" }
  ],
  "steps": [
    { "text": "Render the guanciale over medium heat until the fat runs clear.",
      "ingredients": [{ "ref": 2 }], "heat": "medium",
      "note": "Starting in a cold pan renders the fat before the meat browns." },
    { "text": "Boil the spaghetti in salted water until just short of done.",
      "ingredients": [{ "ref": 1 }, { "ref": 6 }],
      "timers": [{ "duration": "9 min", "label": "pasta" }] },
    { "text": "Off the heat, toss the pasta with the fat, then with the yolks and cheese, loosening with pasta water.",
      "ingredients": [{ "ref": 3 }, { "ref": 4 }, { "ref": 5 }],
      "note": "Off the heat the eggs thicken into a sauce instead of scrambling." }
  ],
  "cuisine": ["italian"],
  "course": ["main"],
  "allergens": ["eggs", "milk", "gluten"],
  "notes": "Goals: …\n\nDefining characteristics: … [source](https://…)\n\nVariations: …",
  "attribution": "Sources: [Title, Publisher](https://…), …\n\nResearched and drafted with AI assistance; check allergens and food-safety guidance before cooking."
}
```

The `…` placeholders stand for your researched text and real links.
`validate_recipe` rejects the `https://…` placeholders as malformed links,
and it should: never save a draft that still contains a placeholder.

## The validation loop

`validate_recipe` returns `issues`. Each has a `path`, a JSON Pointer into
your draft such as `/ingredients/2/quantity` or `/steps/0/temperature`, and a
`message`. Fix exactly that field and validate again. `valid: true` means
`save_recipe` will accept the draft.
