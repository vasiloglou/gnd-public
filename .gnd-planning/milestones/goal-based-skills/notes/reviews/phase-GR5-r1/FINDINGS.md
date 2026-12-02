# GR5 review dispositions

| ID | Observation | Disposition and verification |
|---|---|---|
| F1 | An editable checkout passed the installed-catalog check. The reviewer inferred that a subsequent uv sync could recreate this state in CI. | Fixed. After the locked non-editable sync, CI calls the environment executables directly. The checker also rejects the checkout's source directory. An isolated wheel installation passed. |
| F2 | Optimization stripped catalog and bookmark assertions. | Fixed. The command raises explicit errors. Replayed the installed catalog under optimized Python. |
| F3 | A misspelled destination in a migration row escaped verification. | Fixed. Check destinations against installed goal names and the frozen operation answers. A regression substitutes another valid skill in the targeted-edit row and requires a failure. |
| F4 | The preview pointed to a maintenance guide introduced on this branch using a main-branch URL. | Fixed. Link to the commit containing the guide. |

The independent review covers e6a9150e. The repairs have local verification.
