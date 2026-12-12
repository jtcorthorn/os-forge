# What survives a fresh session?

An event organizer has two meeting briefs. The first says 14 May. A correction says 16 May and leaves the room open. Both files are genuine. The person taking over needs to know which one governs.

## Reproduce the failure

Run `python scripts/check_handoff.py --demo` from the repository root. The script builds a temporary OS, writes two fictional briefs and follows a link in the project map. It then changes that link and repeats the checks. The temporary OS is discarded.

| What the receiving side finds | Structural check | Copy compared with the approved brief |
| --- | --- | --- |
| 14 May, room pending | Pass | Different |
| 16 May, room pending | Pass | Match |

The two files have the same length. A person identified the governing correction in advance. The program checks whether that exact version arrived. It cannot tell which date is true by itself.

## Try one real handoff

1. Choose a task with a known answer. Keep the approved version, its source and one open question with the owner.
2. Give a fresh session only the workspace entry and the task. Ask, “When is the meeting, what changed and what still needs confirmation?” Have it cite the source and show the saved result.
3. Check the date, the correction and the unresolved room. If any are wrong, fix the route at its source and try again from the entry. Keep the first attempt in your notes.

If the job requires an exact copy, run the following from the repository with two separate files you are authorized to read. Substitute the paths selected independently by the owner and receiver.

```text
python scripts/check_handoff.py --approved "review/brief.md" --received "delivery/brief.md"
```

| Status | Exit | Next step |
| --- | --- | --- |
| `match` | 0 | The bytes match. Check the intended reader's actual access separately. |
| `different` | 1 | Check the version and destination. Preserve both copies. |
| `incomplete` | 2 | Resolve missing access, a changing file or two names for the same file. Check again before retrying delivery. |

This comparison reads two local files. It never sends a report, checks a cloud account or edits either copy. A shared document may intentionally have one location. In that case, ask the receiver to open the original and explain the decision. For an edited summary, check meaning and source references directly.

## What changed in practice

| Period | Problem | What to try now |
| --- | --- | --- |
| [October](../CHANGELOG.md#2026-10-21) | Historical links could interfere with a fresh build. | Keep history, check active routes and start with one task. |
| [November](../CHANGELOG.md#2026-11-07) | Setting up several roles added work before the first result. | Start with one assistant and load a shared method when needed. |
| [December](../CHANGELOG.md#2026-12-07) | A new session needs a way to resume. A completed run can still leave the wrong file at the destination. | Start with [the handoff playbook](../assets/blueprint/00_System/Playbooks/CONTINUE.md) and check what arrived. |

## Is it saving time?

Pick comparable tasks with and without the workspace. Alternate which approach goes first on similar but unseen cases. Keep the sources, tools and acceptance standard comparable. Count setup and repairs. Record failures even when a second try works.

| Task and approach | Active minutes | Corrections or prompts for help | Correct on first try? | Source found? | Open issues preserved? |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

Compare median active minutes alongside first-try success and the number of attempts. Report the sample size, dates and missing observations. A faster answer that drops an open issue fails the task. The example above demonstrates a failure mode. It provides no estimate of time saved.
