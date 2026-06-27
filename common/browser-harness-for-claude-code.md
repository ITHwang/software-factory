# Browser Harness for Claude Code

As of June 4, 2026, browser features and browser-use skills are available in Claude, but the seamless browser workflow is primarily available in the Claude desktop application.

In Claude Desktop, browser use can be enabled with the Chrome extension and the desktop browser-use feature. After that setup, Claude can work with the in-app browser or Chrome directly.

In Claude Code (CLI), that same desktop browser-use feature and Chrome extension workflow is not available in the same way. To build a practical browser harness for Claude Code, use these four pieces together:

- Playwright MCP
- Playwright CLI skill
- Chrome DevTools MCP
- Chrome DevTools skills

This document is an early guideline. It is expected to be updated and improved by agents as the setup matures.

## Playwright MCP

Repository:

```text
https://github.com/microsoft/playwright-mcp
```

Install the Playwright MCP server for Claude Code:

```bash
claude mcp add playwright npx @playwright/mcp@latest
```

Verify the server is registered:

```bash
claude mcp list
```

The output should include an entry similar to:

```text
playwright: npx @playwright/mcp@latest - ✓ Connected
```

## Playwright CLI Skill

Repository:

```text
https://github.com/microsoft/playwright-cli
```

Install the Playwright CLI skill:

```bash
playwright-cli install --skills
```

The installer places the skill under `~/.claude/skills`. After installation, Claude Code should be able to see a `playwright-cli` skill.

## Chrome DevTools MCP

Repository:

```text
https://github.com/ChromeDevTools/chrome-devtools-mcp
```

For Claude Code, Chrome DevTools MCP is distributed as a plugin that bundles the MCP server together with related agents and skills. Unlike the Codex CLI flow, there is no separate `claude mcp add` step and no manual clone-and-copy of skills.

Add the plugin marketplace:

```text
/plugin marketplace add ChromeDevTools/chrome-devtools-mcp
```

A successful add should report:

```text
Successfully added marketplace:
chrome-devtools-plugins
```

Install the plugin:

```text
/plugin install chrome-devtools-mcp@chrome-devtools-plugins
```

A successful install should report:

```text
✓ Installed chrome-devtools-mcp. Run /reload-plugins to apply.
```

Reload plugins to apply the installation:

```text
/reload-plugins
```

A successful reload should report the plugin being loaded along with its MCP server and any bundled agents or skills, for example:

```text
Reloaded: 1 plugin · 0 skills · 6 agents · 0 hooks · 1 plugin MCP server · 0 plugin LSP servers
```

## Chrome DevTools Skills

The Chrome DevTools skills (and agents) are bundled with the plugin installed in the previous step. There is no separate clone-and-copy step for Claude Code.

If the plugin reports MCP and agents loaded but a specific skill is not visible, inspect the plugin contents under:

```text
~/.claude/plugins/
```

and re-run `/reload-plugins`.

## Verify the Setup

Start or restart Claude Code after installing the MCP servers and plugin.

Then ask Claude Code whether the browser harness pieces are active. For example:

```text
Can you see the available skills and MCP servers?
```

Claude Code should report access to the relevant MCP/tool surfaces and skills, including Playwright and Chrome DevTools entries.

## Notes and Caveats

- This is a premature guideline and may need updates as Claude Code, MCP servers, and browser-related skills evolve.
- `@latest` is convenient, but it can change behavior over time. Pin package versions if repeatability matters.
- The Chrome DevTools MCP and Playwright MCP servers are complementary. Use Chrome DevTools when debugging an existing browser page, inspecting network/performance/accessibility behavior, or working with Chrome. Use Playwright when scripted browser automation or repeatable tests are a better fit.
- If Claude Code cannot see the skills after installing the plugin, run `/reload-plugins` and re-check `~/.claude/plugins/` and `~/.claude/skills/`.
- If Claude Code cannot see the MCP servers, run `claude mcp list` to inspect what is registered and confirm the `claude mcp add` and `/plugin install` steps completed successfully.
