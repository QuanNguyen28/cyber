# Development timeline · team worksheet

Fill in the original activity fields only from a record or an identified recollection. Leave unknown dates blank. All recorded commit times below use UTC+07. The snapshots are a reconstruction. Seven commits within two seconds cannot establish time spent or the original dates of the prompts.

| Milestone | Actual work date and time | Member(s) and responsibility | Original chat or notebook | Commit time (UTC+07) | Experiment rerun | Observed decision |
|---|---|---|---|---|---|---|
| V0 · Starter | ____ | ____ | ____ | 2026-12-21T11:53:53 / 7869231 | E00 | Isolate the first unimplemented method. |
| V1 · Identity generation | ____ | ____ | ____ | 2026-12-21T11:53:53 / 93536b4 | E01, E08 | Check key generation separately from import. |
| V2 · Certificate verification | ____ | ____ | ____ | 2026-12-21T11:53:53 / f16691d | E02 | Reject invalid signatures before storing a peer. |
| V3 · First message | ____ | ____ | ____ | 2026-12-21T11:53:54 / 66ef4b3 | E03 | Test first receipt and the additional lab reader separately. |
| V4 · Consecutive sends | ____ | ____ | ____ | 2026-12-21T11:53:54 / 79636dc | E04 | Keep the receiving chain for repeated messages. |
| V5 · Two-way chat | ____ | ____ | ____ | 2026-12-21T11:53:54 / 39edade | E05, E09 | Refresh both chains on a new peer key. |
| V6 · Authenticated commit | ____ | ____ | ____ | 2026-12-21T11:53:54 / ff04367 | E06, E10, E11 | Keep the old state until authentication succeeds. |
| V7 · Delayed messages | ____ | ____ | ____ | 2026-12-22T09:27:55 / b1b2ae3 | E07, E12–E23 | Limit outstanding keys per contact and consume each only after authentication. |

## V0 · Starter

- Date, start/end and time zone ____________________
- Contributor, reviewer and roles ____________________
- Prompt P00 · tool, model, original timestamp and export link ____________________
- What the team initially believed ____________________
- Alternative considered and reason for accepting or rejecting it ____________________
- Original experiment command, run date and output location ____________________
- New audit evidence from 22 December 2026 · E00
- Remaining question and trigger for the next step ____________________

## V1 · Identity generation

- Date, start/end and time zone ____________________
- Contributor, reviewer and roles ____________________
- Prompt P01 · tool, model, original timestamp and export link ____________________
- What the team initially believed ____________________
- Alternative considered and reason for accepting or rejecting it ____________________
- Original experiment command, run date and output location ____________________
- New audit evidence from 22 December 2026 · E01, E08
- Remaining question and trigger for the next step ____________________

## V2 · Certificate verification

- Date, start/end and time zone ____________________
- Contributor, reviewer and roles ____________________
- Prompt P02 · tool, model, original timestamp and export link ____________________
- What the team initially believed ____________________
- Alternative considered and reason for accepting or rejecting it ____________________
- Original experiment command, run date and output location ____________________
- New audit evidence from 22 December 2026 · E02
- Remaining question and trigger for the next step ____________________

## V3 · First message

- Date, start/end and time zone ____________________
- Contributor, reviewer and roles ____________________
- Prompt P03 · tool, model, original timestamp and export link ____________________
- What the team initially believed ____________________
- Alternative considered and reason for accepting or rejecting it ____________________
- Original experiment command, run date and output location ____________________
- New audit evidence from 22 December 2026 · E03
- Remaining question and trigger for the next step ____________________

## V4 · Consecutive sends

- Date, start/end and time zone ____________________
- Contributor, reviewer and roles ____________________
- Prompt P04 · tool, model, original timestamp and export link ____________________
- What the team initially believed ____________________
- Alternative considered and reason for accepting or rejecting it ____________________
- Original experiment command, run date and output location ____________________
- New audit evidence from 22 December 2026 · E04
- Remaining question and trigger for the next step ____________________

## V5 · Two-way chat

- Date, start/end and time zone ____________________
- Contributor, reviewer and roles ____________________
- Prompt P05 · tool, model, original timestamp and export link ____________________
- What the team initially believed ____________________
- Alternative considered and reason for accepting or rejecting it ____________________
- Original experiment command, run date and output location ____________________
- New audit evidence from 22 December 2026 · E05, E09
- Remaining question and trigger for the next step ____________________

## V6 · Authenticated commit

- Date, start/end and time zone ____________________
- Contributor, reviewer and roles ____________________
- Prompt P06 · tool, model, original timestamp and export link ____________________
- What the team initially believed ____________________
- Alternative considered and reason for accepting or rejecting it ____________________
- Original experiment command, run date and output location ____________________
- New audit evidence from 22 December 2026 · E06, E10, E11
- Remaining question and trigger for the next step ____________________

## V7 · Delayed messages

- Date, start/end and time zone ____________________
- Contributor, reviewer and roles ____________________
- Prompt P07 · tool, model, original timestamp and export link ____________________
- What the team initially believed ____________________
- Alternative considered and reason for accepting or rejecting it ____________________
- Original experiment command, run date and output location ____________________
- New audit evidence from 22 December 2026 · E07, E12–E23
- Remaining question and trigger for the next step ____________________

## Final verification

Git records the follow-up at 2026-12-22T09:48:25+07:00 (c85c1a5, v7-final). The capture script now verifies the exact passing IDs. The client differs from v7 only in import order. Run 02 supplies E00–E23 in the presentation. Both sets of original logs remain in A2.

- Member who independently repeated the checks ____________________
- Date, machine, commands and output directory ____________________
- Differences observed and follow-up decision ____________________

## Review and presentation

- Team confirmation of AI declaration, scope and dates ____________________
- Final code review by both members ____________________
- Rehearsal date, speaker assignments and time ____________________
- Questions raised during rehearsal and resulting changes ____________________
