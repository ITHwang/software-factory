# Browser Harness for Codex CLI

As of June 3, 2026, browser features and browser-use skills are available in Codex, but the seamless browser workflow is primarily available in the Codex desktop application.

In Codex Desktop, browser use can be enabled with the Chrome extension and the desktop browser-use feature. After that setup, Codex can work with the in-app browser or Chrome directly.

In Codex CLI, that same desktop browser-use feature and Chrome extension workflow is not available in the same way. To build a practical browser harness for Codex CLI, use these four pieces together:

- Chrome DevTools MCP
- Chrome DevTools skills
- Playwright MCP
- Playwright CLI skill

This document is an early guideline. It is expected to be updated and improved by agents as the setup matures.

## Playwright MCP

Repository:

```text
https://github.com/microsoft/playwright-mcp
```

Install the Playwright MCP server for Codex:

```bash
codex mcp add playwright npx "@playwright/mcp@latest"
```

Check that the server was added to `~/.codex/config.toml`:

```toml
[mcp_servers.playwright]
command = "npx"
args = ["@playwright/mcp@latest"]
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

The installer currently places the skill under `~/.claude/skills`. For Codex, copy it into `~/.codex/skills`:

```bash
mkdir -p ~/.codex/skills
cp -p -r ~/.claude/skills/playwright-cli ~/.codex/skills/
```

After copying, Codex should be able to see a `playwright-cli` skill.

## Chrome DevTools MCP

Repository:

```text
https://github.com/ChromeDevTools/chrome-devtools-mcp
```

Install the Chrome DevTools MCP server for Codex:

```bash
codex mcp add chrome-devtools -- npx chrome-devtools-mcp@latest
```

Check that the server was added to `~/.codex/config.toml`. It should contain a Chrome DevTools MCP server entry similar to:

```toml
[mcp_servers.chrome-devtools]
command = "npx"
args = ["chrome-devtools-mcp@latest"]
```

## Chrome DevTools Skills

Clone the Chrome DevTools MCP repository:

```bash
git clone https://github.com/ChromeDevTools/chrome-devtools-mcp.git
```

Create the Codex skills directory for Chrome DevTools:

```bash
mkdir -p ~/.codex/skills/chrome-devtools
```

Copy the skill set from the cloned repository into Codex skills:

```bash
cp -p -r chrome-devtools-mcp/skills/* ~/.codex/skills/chrome-devtools/
```

After copying, Codex should be able to see Chrome DevTools-related skills such as browser automation, accessibility debugging, performance debugging, and troubleshooting skills, depending on what exists in the cloned repository.

## Verify the Setup

Start or restart Codex CLI after installing the MCP servers and skills.

Then ask Codex whether the browser harness pieces are active. For example:

```text
Can you see the available skills and MCP servers?
```

Codex should report access to the relevant MCP/tool surfaces and skills, including Playwright and Chrome DevTools entries.

## Notes and Caveats

- This is a premature guideline and may need updates as Codex CLI, MCP servers, and browser-related skills evolve.
- `@latest` is convenient, but it can change behavior over time. Pin package versions if repeatability matters.
- The Chrome DevTools MCP and Playwright MCP servers are complementary. Use Chrome DevTools when debugging an existing browser page, inspecting network/performance/accessibility behavior, or working with Chrome. Use Playwright when scripted browser automation or repeatable tests are a better fit.
- If Codex cannot see the skills after copying them, restart Codex CLI and re-check the skill directory paths.
- If Codex cannot see the MCP servers, inspect `~/.codex/config.toml` and confirm the `codex mcp add` commands completed successfully.
