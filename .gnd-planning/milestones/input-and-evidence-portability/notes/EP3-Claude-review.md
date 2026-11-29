# EP3 independent phase review

Edited for publication. This is a summary of the direct Claude Code opinion on a04f0713. The original stdout SHA-256 is `f241db377c0f4295b3facf6e7b137a123ec0b2f185845698c4f8fc95e674abae`. Claude verified the hashes of all files in the brief. Its verdict was CHANGES_REQUESTED.

- F1. Close could accept an older terminal envelope without verifying the contract digest retained at launch. This affects the v6 declared-adapter path. The reviewer identified the inconsistency by inspection and recommended checking the immutable launch binding independently of the terminal envelope.
- F2. A contract-bound session with no declared walk floor could receive a diagnostic referring to a walk floor for an empty list of cases.

Claude traced candidate classification through publication, patching, snapshot loading and replay. It checked previously untested suffixes with Python 3.14, including trailing dots, multiple suffixes, dotfiles, and alternate spellings for Markdown and HTML. The fixed table selected the documented values and historical formats still used the host registry. The reviewer did not execute the full fresh-session matrix. Its opinion covers the original change only.
