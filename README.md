# IT4010E · End-to-End Encrypted Chat

Nguyễn Hoàng Quân and Bùi Nguyên Vũ · SoICT, HUST

**Run V7** from this directory on macOS or Linux. The final hand-in client is [project2/src/messenger.py](project2/src/messenger.py). It uses the supplied library and runs against the unmodified Stanford tests. Python 3.13 is recommended. The upstream test timeout decorator uses POSIX signals.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r project2/requirements.txt
python -m unittest discover -s project2/tests -v
python tools/test_client.py -v
python demo_conversation.py
```

## Presentation and hand-in files

- [Preview the 30 English images](visual/PREVIEW.jpg) and [open any of the 76 full-size PNGs](visual/INDEX.md). The talk targets 13 minutes 51 seconds. The last 46 images are evidence for questions.
- [English speaker script](visual/SPEAKER_NOTES.md), [oral defense practice](visual/DEFENSE.md) and [image rebuild instructions](visual/README.md).
- The lab sheet names three deliverables. See [messenger.py](project2/src/messenger.py), [Answers.pdf](Answers.pdf) and [Members.txt](Members.txt). Enter the two student IDs in Members.txt and record the team's own dates and responsibilities in the [timeline](evidence/A3/TIMELINE.md). Run `python3 visual/package_outputs.py` to refresh the two local ZIPs.
- The instructor's later announcement requests one slides.pdf with the evidence included. These PNGs are the requested image assets. The short-answer PDF is a separate lab document.

## What changed

Each user checks CA-signed identity certificates and keeps a separate root, send chain and receive chain per peer. The lab requires designated government access to each message. That trust assumption differs from ordinary two-party end-to-end messaging. V7 accepts delayed packets under a per-peer bound and only commits state on successful authentication. This single-process Python exercise has no network stack, persistent storage or guaranteed memory wiping.

| Snapshot | Main change | Rerun out of 18 | Evidence |
|---|---|---:|---|
| V0 | Inspect the supplied stubs | 0 | E00 |
| V1 | Generate a local identity and certificate | 0 | E01, E08 |
| V2 | Verify and store peer certificates | 3 | E02 |
| V3 | First encrypted message and required lab copy | 11 | E03 |
| V4 | Consecutive sends on a chain | 13 | E04 |
| V5 | Two-way DH transitions | 18 | E05, E09 |
| V6 | Commit only on authentication | 18 | E06, E10–11 |
| V7 | Recover delayed messages within a limit | 18 | E07, E12–23 |

The 18 include 16 required and two labelled extra credit. The supplied cases alone did not demonstrate rollback or reverse delivery. [V7 results](V7-delayed-messages/RESULT.md) explain those checks. The eight supplemental tests are separate from the 18. The earlier demo-output.txt records the original V6 demonstration. E20 captures the current V7 demo.

## Oral defense in under a minute

```sh
python tools/experiment.py rollback v5
python tools/experiment.py rollback v6
python tools/experiment.py order v6
python tools/experiment.py order v7
python tools/experiment.py cross v7
```

Look for unchanged=False versus unchanged=True, then compare whether B decrypts before A. All use fresh synthetic sessions. No real credentials or message content are needed.

## Evidence and authorship

- [A1 · Prompts and fresh AI answers](evidence/A1/README.md). Earlier AI transcripts are unavailable. Codex assisted with the V7 extension, experiments, writing and artwork.
- [A2 · All 24 commands, outputs and run instructions](evidence/A2/README.md). Run `python tools/capture.py .rehearsal/run-01` for a new batch. Use an unused directory.
- [A3 · Git through the code freeze](evidence/A3/git-log.txt), [tags](evidence/A3/tags.txt) and [editable timeline](evidence/A3/TIMELINE.md). Local lightweight tags were assigned on 22 December 2026 without changing commit dates. Run 01 corresponds to v7. Run 02 corresponds to v7-final and supplies the images and short answers. The older snapshots are a reconstruction. Team activity dates require independent records.
- [Members](Members.txt) and [six short answers](Answers.md). Fill in student IDs before submission.
- [Instructor guide](docs/work-process-slides-template.pdf) and [local assignment](docs/Lab-Double-Ratchet-Chat%20%281%29.pdf).
- [Stanford handout](https://securitylab.github.io/cs255-winter26/hw/proj2.pdf), [starter archive](https://cs255.stanford.edu/hw/proj2.zip), [Signal specification](https://signal.org/docs/specifications/doubleratchet/). Starter ZIP SHA-256 `d5e03c552dbf4486f097c7ce4ff63c929c113c2c4d3e85e1aabb27180cf75e68`.

Compare the code with `git diff stanford-starter v7-final -- project2`. Only messenger.py changed. The two original PDF files and original code belong to their respective authors. Keep coursework and evidence within the course.
