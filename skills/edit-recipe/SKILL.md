---
name: edit-recipe
description: Change a recipe in the user's Crisp cookbook from a natural-language instruction, such as scaling it, converting units, adding substitutes or notes, correcting steps, or translating it. Saves a new revision of the user's own recipe, or a fork of someone else's. Use when the user asks to modify, adjust, adapt, scale, convert, translate, or correct an existing Crisp recipe. Requires the crisp MCP server (crisp-mcp).
---

# Edit a recipe

Apply the change the user asked for, and only that change, to an existing
Crisp recipe. Then save it as a new revision.

## Workflow

1. **Find the recipe.**
   - Use `list_recipes` with words from the user's request. If a server is
     configured and the library has no match, use `search_server`.
   - If more than one recipe matches, list them and ask which one.
2. **Read it** with `get_recipe`. Look at its `notices`.
   - If saving would lose something (text in other languages, or formatting),
     tell the user before you save.
   - Photos, nutrition, and extension data are kept automatically.
3. **Apply the change** to the returned `draft`, following the rules below.
   Leave every field the instruction does not touch exactly as it was.
4. **Validate** with `validate_recipe`, passing the same `based_on`, and fix
   every issue by its `path`. Keep each step's `ref` as `get_recipe`
   returned it, so the step's photo stays attached; a new step has no `ref`.
5. **Save** with `save_recipe`. Pass the recipe's `doc_id` as `based_on`,
   and the `revision` that `get_recipe` returned as `expected_revision`.
   - If the save is refused because the recipe changed since you read it,
     read it again and reapply the change; never save over the newer
     revision.
   - The result's `outcome` is `revised` when the recipe is the user's own,
     or `forked` when it is someone else's. A fork is a new recipe that
     credits the original.
   - Tell the user which outcome occurred.
6. **Report the change in prose:** what changed, what deliberately did not,
   and any caveat.
7. **Publish** with `publish_recipe` only if the user asks.

## Rules by kind of edit

- **Scaling** ("make it serve 8"):
  - Change `yield.amount`, and multiply every quantity that is not `fixed`
    by the same factor, including step portions and `alt` measures.
  - Round to amounts a cook can measure, and keep counts of whole items
    whole.
  - Do not scale times, except when a source says they change with batch or
    pan size. Note when equipment needs to change, such as a bigger pan.
- **Unit conversion** ("convert to metric"):
  - Put the requested system in `quantity` and keep the original in `alt`.
  - Use standard conversions; for baking, convert volume to weight only when
    you have a cited density for that ingredient.
  - Convert temperatures, and keep the `target`.
- **Substitutions and dietary adaptations** ("make it vegetarian"):
  - Add the substitute under `substitutes`, or replace the ingredient if the
    user asked for a replacement.
  - Note what the substitute changes. Update `diet` and `allergens` so they
    stay true.
  - If the adaptation breaks one of the dish's defining characteristics, say
    so plainly, and change the title only if the user agrees.
- **Corrections and new facts:**
  - Apply the build-recipe skill's research method to any new claim:
    open the sources, cite them in `notes` or `attribution`, and label the
    claim as a fact, convention, variation, or preference.
- **Translation:**
  - A draft holds one language, so saving a translation as a revision would
    replace the original text.
  - Instead, save the translation as a new recipe (no `based_on`). Name the
    original's `doc_id` and title in `attribution`, and keep every original
    citation.

## Never

- Never remove or weaken an existing citation, or other authors' credits in
  `attribution`.
- Never describe the edited recipe as "improved", "better", "the best", or
  "more authentic". Describe what changed.
- Never publish without an explicit request.
