# crisp-skills

Agent skills for [Crisp](https://github.com/justin13888/Crisp), the
offline-first cookbook. Use them to have an LLM research a dish and write it
into your Crisp library as a signed, cited recipe, or to edit a recipe you
already have from a plain-language instruction.

| Skill | Use it to |
| --- | --- |
| [`build-recipe`](skills/build-recipe/SKILL.md) | Research a dish and save one representative recipe for it, with its goals, defining characteristics, and technique tips, every one cited |
| [`edit-recipe`](skills/edit-recipe/SKILL.md) | Scale, convert, adapt, correct, or translate an existing recipe, saved as a new revision |

**The rule both skills follow:** never present a recipe as "the best" or "the
authentic one", because neither is verifiable. Instead, they record:

- what can be checked: protected-designation specifications, documented
  history, and food science;
- where cooks differ: regional conventions and variations;
- what is simply taste.

Each point is cited, and contested points are marked as contested.

## Requirements

The skills write recipes through **`crisp-mcp`**, the Crisp MCP server, which
signs them with your own key. Install it from the Crisp repository and
configure it as described in
[docs/mcp.md](https://github.com/justin13888/Crisp/blob/master/docs/mcp.md):

```bash
git clone https://github.com/justin13888/Crisp && cd Crisp
cargo install --path mcp
```

The skills also need web search and page fetching in the agent.

## Install

### As a Claude Code plugin

The plugin bundles both skills and declares the `crisp` MCP server, which it
configures from your environment variables:

```bash
export CRISP_KEY_FILE="$HOME/.config/crisp/crisp-identity.crispkey"
export CRISP_KEY_PASSPHRASE_FILE="$HOME/.config/crisp/passphrase"
export CRISP_DISPLAY_NAME="Your Name"
```

```text
/plugin marketplace add justin13888/crisp-skills
/plugin install crisp@crisp-skills
```

If you already added the server yourself with `claude mcp add crisp`, remove
one of the two so that only one `crisp` server runs.

### As plain skills

The skills are ordinary [Agent Skills](https://agentskills.io): folders that
each hold a `SKILL.md`. To use them without the plugin, clone this repository
and copy or link the folders into your agent's skills directory. For Claude
Code:

```bash
git clone https://github.com/justin13888/crisp-skills
ln -s "$PWD/crisp-skills/skills/build-recipe" ~/.claude/skills/build-recipe
ln -s "$PWD/crisp-skills/skills/edit-recipe" ~/.claude/skills/edit-recipe
```

Then add the MCP server as described in docs/mcp.md.

## Use

> Research cacio e pepe and add it to my cookbook.

> Scale my carbonara to 8 servings and convert it to US measures.

> Add a vegetarian substitute to the ragù and update its diet tags.

Recipes are saved to your local Crisp library. A recipe is published to your
Crisp server only when you ask.

## Contributing

The skills call the `crisp-mcp` tools by name: `crisp_status`,
`validate_recipe`, `save_recipe`, `list_recipes`, `get_recipe`,
`publish_recipe`, and `search_server`. `scripts/check_skills.py` checks that
every skill has valid frontmatter, that its links resolve, and that it names
only those tools. CI runs the same check:

```bash
python3 scripts/check_skills.py
```

## License

MIT
