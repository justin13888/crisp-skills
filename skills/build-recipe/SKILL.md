---
name: build-recipe
description: Research a dish from authoritative sources and write it into the user's Crisp cookbook as a signed recipe. Separates verifiable facts about the dish from regional convention and personal preference, and cites every source. Use when the user asks to find, research, write, or add a recipe for a named dish, or wants an "authentic", "traditional", or "proper" version of one. Requires the crisp MCP server (crisp-mcp).
---

# Build a recipe

Turn "make me a recipe for X" into a researched, cited recipe saved in the
user's Crisp library. The goal is not to find *the* recipe. It is to
establish what the dish is:

- the outcome it aims for;
- the characteristics that define it, which you can verify;
- the techniques that achieve them, and why they work.

Then write one representative version that honours all of these.

## Non-negotiables

- **Never call a recipe the best, the authentic one, the original, or the
  definitive version.** "Best" is not verifiable.
  - Frame the saved recipe as *a representative version that meets the dish's
    defining characteristics*.
  - If the user asks for "the best" or "the authentic" recipe, say once,
    briefly, that you will identify what makes the dish what it is and give a
    version faithful to that. Then do so.
- **Every factual claim about the dish is cited**, and labelled as a fact,
  a convention, a variation, a preference, or contested
  ([research method](references/research-method.md)). Facts about food safety
  come from food-safety authorities only.
- **Cite only pages you actually opened in this session.** Never reconstruct a
  URL from memory or guess one. If a claim has no source you can open, state
  it as unverified or leave it out.
- **Write the method in your own words.** Ingredient lists are facts; a
  source's prose is not yours to copy. Credit every source in `attribution`.
- **Save only a draft that `validate_recipe` passes. Publish only when the
  user explicitly asks.**

## Workflow

1. **Scope.** Pin down:
   - the dish;
   - servings;
   - units: metric, US, or both;
   - dietary constraints;
   - the recipe's language.

   Ask only about what would materially change the recipe. Otherwise default
   to 4 servings, metric with US equivalents in `alt`, and the user's
   language, and say which defaults you used.
2. **Check what exists.**
   - Call `crisp_status`. If it reports a `signer_problem`, tell the user what
     to configure; you can still research and validate.
   - Call `list_recipes` with the dish name.
   - If a server is configured, call `search_server`.
   - If the user already has this dish, offer to improve it with the
     `edit-recipe` skill rather than create a duplicate.
3. **Research.** Follow
   [references/research-method.md](references/research-method.md).
   - Use at least three independent sources.
   - Include a formal specification when one exists, and a source from the
     dish's place of origin, searched in its original language.
4. **Build the evidence table.** For each claim, record:
   - what it says;
   - its type: fact, convention, variation, preference, or contested;
   - its sources.

   Keep the table; you report it at the end.
5. **Define the dish.** From the table, write:
   - **Goals:** the target texture, flavour, and appearance, and what a
     well-made version is judged on.
   - **Defining characteristics:** what the dish must have, or must not have,
     to be recognised as itself, each with a citation.
   - **Common deviations,** and what each changes.
6. **Choose the representative version.** It must satisfy every defining
   characteristic and follow the conventions most tier 1–3 sources agree on.
   Wherever sources diverge, pick one option, note the alternatives, and say
   why you picked it.
7. **Draft** the recipe as JSON. Map your research onto the fields as
   [references/drafting.md](references/drafting.md) describes.
8. **Validate.** Call `validate_recipe` and fix every issue by its pointer.
   Repeat until `valid` is true.
9. **Save.** Call `save_recipe` with no `based_on`. Keep the returned
   `doc_id`.
10. **Report** to the user:
    - what was saved, and its `doc_id`;
    - the goals and defining characteristics, with citations;
    - the choices you made between variations;
    - every caveat: single-source facts, contested points, anything left
      unverified.
11. **Publish** with `publish_recipe` only if the user asks.

## If something fails

- **`validate_recipe` reports an issue.** Each issue's `path` points at the
  draft field to fix. Change only that field and validate again.
- **`save_recipe` names a missing variable** (such as `CRISP_KEY_FILE` or
  `CRISP_DISPLAY_NAME`). Relay it to the user word for word; nothing was
  saved.
- **The sources disagree on something defining.** Do not average them.
  Present both positions in `notes` and mark the point contested.
