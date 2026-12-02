# GR3 blind routing evaluation

Each host received the same 33 installed descriptions and 46 synthetic prompts. The answer key was withheld. Claude ran Opus with tools disabled, and Codex ran in an ephemeral read-only session outside the repository. The owner explicitly approved these transmissions.

| Round | Claude | Codex | Outcome |
|---|---|---|---|
| 1 | 46/46 | 45/46 | Codex explained the right DDL import steps but chose the router. |
| 2 | 45/46 | 46/46 | Claude asked the right clarification about a legacy text request but chose the modeling skill. |
| 3 | 46/46 | 46/46 | Both chose the expected destination on all prompts, including direct DDL import guidance and router clarification for an ambiguous legacy invocation. |

Retained JSON includes the proposed action for every case. The check measures selection and proposed behavior on a fixed corpus after tuning. Command-level tests cover execution.
