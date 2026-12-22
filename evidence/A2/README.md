# A2 · Reproduction guide

Run from the repository root in a fresh Python 3.13 environment. Capture code uses sys.executable to run Python in the same environment. The recorded commands below assume activation.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r project2/requirements.txt
python tools/capture.py .rehearsal/run-01
```

The published images and answers use [run 02](run-02/) at v7-final. The capture checks both the count and exact test IDs at each checkpoint. [Run 01](run-01/) is preserved at v7. E00–E20 are byte-identical across both runs. The last tests and benchmark record run-specific timings. Only import order changed in the client between runs.

Choose a new directory for each batch. The original evidence stays intact. [Manifest](run-02/manifest.txt) lists versions, timestamp and digests. The first five full-suite runs intentionally exit 1 because the snapshots are incomplete. The wrapper executes the original tests with unittest, counts results and suppresses verbose chatter. E22 is the full verbose run. E09 and E11 verify the historic observations by design. Timings will vary.

| ID | Exact command | Output |
|---|---|---|
| E00 | `python tools/experiment.py suite v0` | [Log · exit 1](run-02/E00.txt) |
| E01 | `python tools/experiment.py suite v1` | [Log · exit 1](run-02/E01.txt) |
| E02 | `python tools/experiment.py suite v2` | [Log · exit 1](run-02/E02.txt) |
| E03 | `python tools/experiment.py suite v3` | [Log · exit 1](run-02/E03.txt) |
| E04 | `python tools/experiment.py suite v4` | [Log · exit 1](run-02/E04.txt) |
| E05 | `python tools/experiment.py suite v5` | [Log · exit 0](run-02/E05.txt) |
| E06 | `python tools/experiment.py suite v6` | [Log · exit 0](run-02/E06.txt) |
| E07 | `python tools/experiment.py suite v7` | [Log · exit 0](run-02/E07.txt) |
| E08 | `python tools/experiment.py identity v1` | [Log · exit 0](run-02/E08.txt) |
| E09 | `python tools/experiment.py rollback v5` | [Log · exit 0](run-02/E09.txt) |
| E10 | `python tools/experiment.py rollback v6` | [Log · exit 0](run-02/E10.txt) |
| E11 | `python tools/experiment.py order v6` | [Log · exit 0](run-02/E11.txt) |
| E12 | `python tools/experiment.py order v7` | [Log · exit 0](run-02/E12.txt) |
| E13 | `python tools/experiment.py cross v7` | [Log · exit 0](run-02/E13.txt) |
| E14 | `python tools/experiment.py delayed v7` | [Log · exit 0](run-02/E14.txt) |
| E15 | `python tools/experiment.py bound v7` | [Log · exit 0](run-02/E15.txt) |
| E16 | `python tools/experiment.py loss v7` | [Log · exit 0](run-02/E16.txt) |
| E17 | `python tools/experiment.py peers v7` | [Log · exit 0](run-02/E17.txt) |
| E18 | `python tools/experiment.py trace v7` | [Log · exit 0](run-02/E18.txt) |
| E19 | `python tools/experiment.py rollback v7` | [Log · exit 0](run-02/E19.txt) |
| E20 | `python demo_conversation.py` | [Log · exit 0](run-02/E20.txt) |
| E21 | `python tools/test_client.py -v` | [Log · exit 0](run-02/E21.txt) |
| E22 | `python -m unittest discover -s project2/tests -v` | [Log · exit 0](run-02/E22.txt) |
| E23 | `python tools/benchmark.py` | [Log · exit 0](run-02/E23.txt) |

## Run the focused tests in the original checkpoints again

These are equivalent rerun commands for the saved focused test selections. Historical Windows logs contain abbreviated PowerShell commands. Use the following POSIX commands from the repository root with the virtual environment active. The first two are expected to stop in unimplemented methods.

```sh
PYTHONPATH="V0-starter:project2/src:project2/tests" python -m unittest -v test_messenger
PYTHONPATH="V1-certificate-generation:project2/src:project2/tests" python -m unittest -v test_messenger.TestFramework.test_01_import_certificate
PYTHONPATH="V2-certificate-verification:project2/src:project2/tests" python -m unittest -v test_messenger.TestFramework.test_01_import_certificate test_messenger.TestFramework.test_06_invalid_certificates_are_rejected
PYTHONPATH="V3-first-message:project2/src:project2/tests" python -m unittest -v test_messenger.TestFramework.test_03_receive_encrypted_message test_messenger.TestFramework.test_05_government_can_decrypt
PYTHONPATH="V4-symmetric-ratchet:project2/src:project2/tests" python -m unittest -v test_messenger.TestFramework.test_09_alice_send_bob_stream_messages_with_no_response test_messenger.TestFramework.test_03_receive_encrypted_message
PYTHONPATH="V5-dh-ratchet:project2/src:project2/tests" python -m unittest -v test_messenger.TestFramework.test_04_conversation test_messenger.TestFramework.test_10_alice_send_bob_stream_messages_with_infrequent_response
PYTHONPATH="V6-transactional-authentication:project2/src:project2/tests" python -m unittest -v test_messenger
(cd project2/tests && python test_messenger.py)
```

The standard script in the last command prints its own summary even on failure. E22 uses unittest discovery for a reliable process exit code. Run `python project2/src/question_6_code.py` to see one full benchmark trial. E23 reports all five observations and their median.
