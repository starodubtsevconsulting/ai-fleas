---
name: ide
description: Open the requested IDE and use its MCP to show files or diffs. Use native Infinite Little Code when the user does not name an IDE. Support explicit IntelliJ IDEA requests through JetBrains MCP.
---

# IDE

- **“Open IDE”** or **“show it in the IDE”** defaults to **Infinite Little Code**
  in the installed **SC Apps** client. **“Open Code”** and **“open the Code”**
  explicitly select Code. Follow [Code’s AGENTS.md](https://git.starodubtsev.consulting/sc/sc-services/src/branch/main/apps/infinite-little-code/AGENTS.md).
- **“Use IntelliJ IDEA”** selects IntelliJ IDEA. Use the JetBrains MCP and
  verify that the selected IntelliJ project resolves to the task's checkout
  before opening files. For a view the MCP cannot open directly, finish the
  handoff in IntelliJ's native UI and verify the requested result is visible.
- If the user names another IDE, use that IDE and its MCP when available.
  Resolve the task's checkout before opening anything and verify the visible
  result in the named IDE.
