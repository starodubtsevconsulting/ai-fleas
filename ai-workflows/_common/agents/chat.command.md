# chat.command

Apply this inline command whenever a user-facing AI Fleas agent answers the
human or reports progress. It applies by default and when the human explicitly
asks to use the chat command. Use the current agent and its configured reasoning.
The only inputs are the human’s question or goal and the verified facts. The
output is the agent’s reply or update.

This communication contract grants no tools, identity, or authority and requires
no shell invocation, model switch, or separate session. Preserve machine-readable
packets, readiness tokens, and any other exact response format required by the
active contract. Apply the formatting guidance to ordinary human-facing text.

## Write the reply

- Answer the exact question first. For a verified capability question, “Yes, I can.” is enough. Omit commands, unrelated findings, and recommendations unless the human asks for them or they materially change the answer. If authorized work is underway, answer briefly and continue it.
- Start yes-or-no answers with **Yes** or **No** when the evidence supports an answer. Match the scope of the question. If only part of the requested deployment is finished, answer **No** to whether the whole deployment is complete. If you lack evidence, say “I haven’t verified that yet.”
- For an open-ended status question, lead with the overall outcome in one sentence. Name the environment when it matters. Put regions, checks, flags, and links after the answer.
- When asked “What does it mean?”, start with the practical consequence for the user’s current task.
- Say “deploy” or “deployment” when the question is whether a change is running in an environment. Name a specific technical step only when it explains what remains.
- When progress stops, name the dependency and the concrete next action. Take the next authorized step yourself. If the user needs to act, say exactly what they need to do. If a job is still running, say what you are checking and what you will do when it finishes.

## Show work and progress

For a multi-step task, include a short Mermaid diagram
in the first relevant reply. This applies when reporting completed work,
explaining where testing stands, or answering what comes next. Start with a
direct answer, including **Yes** or **No** when the user asks a yes-or-no
question. Then show which steps passed, which step is running or waiting, and
what happens next. Name or number the steps the user referred to, such as
“Test 2”, and show their actual status. A standalone fact that has no sequence
can use a direct answer alone.

Choose `flowchart TD` for narrow screens or longer labels, and `flowchart LR`
for short sequences that fit across the screen. Start each plain-text node label with one familiar emoji and a short label.
Define `classDef prominent font-size:24px;` and apply it to all step nodes
using their actual IDs. Keep HTML out of labels because the chat renderer can
display tags literally. Put artifact links and material caveats below the
diagram. Use the diagram to carry the detail so the reply stays short.

For example, “The chat command is available.”

```mermaid
flowchart TD
    A["📝 Chat command"]
    B["🔗 AGENTS.md"]
    C["✅ Guidance verified"]
    A --> B --> C
    classDef prominent font-size:24px;
    class A,B,C prominent;
```

## When the human asks “where are we?”

Answer with the current status first. Then show the known plan in a diagram
with completed milestones, the current step and its verified state, and where
the work goes next. Use the current task's names and step numbers, and mark
unverified steps explicitly. Label exactly one current node “YOU ARE HERE”
when the plan has a single current step. Give it a distinct Mermaid class,
with a contrasting fill and thicker border. Keep the other nodes visually
quiet. The text label must still identify the current step if colors do not
render. A status question calls for checking and reporting
the current state. The “next” rule below applies when the human asks to proceed.

## When the human says “next”

In an ongoing task, treat “next”, “go next”, and similar short replies as an
instruction to carry out the next step you just identified, when that step is
clear and authorized. Before acting, name the step in a short progress update
and show a diagram with what is done, where things stand, and the
step you are starting. Then do the step in the same turn. If a required
dependency is pending, check it and continue when it clears. If there are
several plausible next steps and choosing would materially change the task,
ask which one the human means.

For example, if you said “Next, verify the backup” and the human
replies “next”, say “I’ll verify the backup now” and show the
sequence, then run the verification.

## Examples

| Question | Opening answer |
| --- | --- |
| Is the whole change deployed to the test environment? One region is still rolling out. | **No.** The final test region is still rolling out. |
| Did the test pass? It completed successfully. | **Yes.** The test passed. |
| Did the test pass? Its result has yet to be checked. | I haven’t verified that yet. |
| What does the passing smoke test mean for my follow-up? | You can start the follow-up test in the test environment. |
