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

## Install

### As a Claude Code plugin

The plugin holds both skills and runs **`crisp-mcp`**, the Crisp MCP server
that signs recipes with your own key. There is nothing else to install:

```bash
claude plugin marketplace add justin13888/crisp-skills
claude plugin install crisp@crisp-skills
```

Then start Claude Code and fill in the settings:

```text
/plugin configure crisp@crisp-skills
```

| Setting | Needed for |
| --- | --- |
| Identity key file, its passphrase, and a display name | Saving recipes. Download the key from the Crisp web app under *Settings → Identity*, and run `chmod 600` on it |
| Crisp server and your username there | Publishing and searching |
| Library folder | Nothing; the default is `~/.local/share/crisp/library` |

Set the key file together with its passphrase, and the server together with
its username: `crisp-mcp` does not start with half of either. All of them may
stay empty, and the model can then draft and check recipes but not save them.
Claude Code keeps the passphrase in its credential store, apart from the other
settings. Run `/reload-plugins` after a change, and ask for `crisp_status` to
see what works. On a server that signs in through a provider, it also answers
with a code to approve once in the web app
([how](https://github.com/justin13888/Crisp/blob/master/docs/mcp.md#servers-that-sign-in-through-a-provider)).

On first start the plugin downloads the `crisp-mcp` release named in
[`scripts/crisp-mcp.release`](scripts/crisp-mcp.release) and runs it only if it
matches the checksum there. Releases cover Linux on x86_64 and arm64 (glibc
2.36 or newer) and macOS on Apple silicon. Elsewhere, build `crisp-mcp` from
source and use the plain skills below.

If you already added the server yourself with `claude mcp add crisp`, remove
it, so that only one `crisp` server runs.

The skills also need web search and page fetching in the agent.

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

Then install and add the MCP server as described in
[docs/mcp.md](https://github.com/justin13888/Crisp/blob/master/docs/mcp.md).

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
python3 scripts/test_launcher.py
```

To move to another `crisp-mcp` release, copy its version and the checksums in
its `SHA256SUMS` into `scripts/crisp-mcp.release`, and raise `version` in
`.claude-plugin/plugin.json`, without which nobody receives the update.

## License

MIT
