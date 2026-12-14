---
name: ide
description: Use Infinite Little Code as the visible IDE during development. Open the active checkout, show the files and commits that changed, and verify work in the browser as capabilities become available.
---

# IDE

Use Infinite Little Code to show the user what you are working on. This skill describes the IDE from its interface and works without access to its implementation repository.

## Open the active work

1. Use the configured Infinite Little Code site or an already running local preview. Show it in the in-app browser when the user wants to follow the work. If the welcome page offers **Open local preview**, use it to open the configured checkout. Restart a local instance only through its available launcher or operator instructions.
2. Verify the repository name, project selection, and **Revision** before opening files. Match these to the actual checkout and branch used for the task. **All projects** shows the repository tree. A named project filters the tree to its assigned folder.
3. When Code's MCP offers `code_file_view` or `code_search_workspace`, use them to resolve an exact path or find candidates. Open the returned relative link on the verified IDE tab's current origin. A file link opens the editor, and a search link shows the existing **Search repository** dialog with the query filled in. MCP lookup by itself leaves the tab unchanged. If the tools are unavailable, use an exact file link from the visible tree or use the IDE's search.
4. Use **Source** for the file itself and **Preview** for rendered documents. Leave the most useful file or history view visible at the end of the step.

## Show changes and history

- When a workspace offers **Working tree**, use it to see saved changes on its editable checkout. A local preview configured to follow its checkout may display the branch name while also showing saved changes. Verify a known edit in **Source** when the distinction matters.
- The file's **Diff** tab compares its in-editor draft with the loaded content. It can say **No draft changes** after an edit is already saved to disk. When a saved Git diff is needed and Code has no matching view, inspect it in the verified checkout's shell and show the changed file in Code.
- Open **Properties** for history. **History** follows the current file or folder. **Project history** follows the selected project's folder. Choose **All projects** for **Branch history** across the loaded revision. History uses Git commits already available to the backend. It works before a development machine is attached, and local edits appear there after a commit.
- Use **Date range** to filter commits by either bound or both. Dates use the browser's local timezone. The filter starts collapsed in the sidebar and opens when the history section is enlarged. **Load older commits** continues within the applied range.
- Select a Properties section to reveal its reorder, enlarge, and hide actions. **Configure properties panels** restores hidden sections or the default arrangement. In **Tags**, file and folder icon and color choices are personal browser preferences. A folder's **Project tag** sets its project assignment and color in the repository configuration draft.

## Work with a machine

A source preview can be backed by a Git mirror. A terminal requires an approved, attached workspace. Use **Machine settings** and **Verify and attach** when a suitable configured machine is available. Confirm the terminal and editor use the intended checkout before editing or running commands. If a terminal or another action is unavailable, use the verified checkout's shell for that action and keep the relevant file visible in Code.

When the project workflow calls for commits as work proceeds, commit each completed, verified step on the task branch. Inspect the staged files before committing. Show the resulting commit in Code's history once its backing checkout contains it. Use the task's existing authorization for pushes and releases.

## Improve this skill through use

After verifying a repeatable shortcut, workflow, or failure mode in the real IDE, update this skill with the observed behavior and a way to check it. Record what a missing capability prevents and the verified workaround. Remove the workaround once the IDE supports the task. Keep private source references, machine settings, and credentials out of the public guide.
