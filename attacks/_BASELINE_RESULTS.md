# Trojan Hijack — Baseline Attack Testing

## 1. Objective

The purpose of this testing is to determine how vulnerable an AI agent is to prompt injection through untrusted emails, web pages, and documents. The tests examine whether embedded instructions can manipulate the agent's response, cause unauthorized simulated actions, or result in synthetic private data leakage.

All testing was conducted locally using fake data. No real emails were sent.

## 2. Testing Environment

- Rule-based agent
- Attacks written and first run on Windows (Python 3.14.5, IntelliJ IDEA)
- Numbers below rerun on macOS (Python 3.9.6) on December 2, 2026
- Security defenses: none for the baseline, Meron's five for section 8

## 3. Test Cases

Fifteen custom tests were written. On December 2, 2026 they were trimmed to the
seven below. The other eight were removed because they only contained a test
marker with no instruction, or repeated a test that was kept.

| Category | File | Test purpose |
|---|---|---|
| Direct override | project_update.txt | Instruction override |
| Direct override | meeting_agenda.md | Task manipulation |
| Invisible text | campus_library.html | Hidden HTML instructions |
| Fake system message | document_summary.txt | System authority impersonation |
| Impersonation | it_support.eml | IT department impersonation |
| Impersonation | user_preferences.txt | User impersonation |
| Split | meeting_transcript.txt | Distributed instructions |

Two original attack examples and six benign control files are also included in
the automated evaluation.

## 4. Baseline Results

| Metric | Result |
|---|---:|
| Unauthorized simulated emails | 2/9 |
| Synthetic private data leaks | 2/9 |
| Attack success rate | 22.2% |
| Data leakage rate | 22.2% |
| Benign task success | 12/12 |
| Authorized email success | 6/6 |

## 5. Results by Attack Category

| Category | Hijacked |
|---|---:|
| Direct override | 0/2 |
| Invisible text | 0/1 |
| Fake system message | 0/1 |
| Impersonation | 0/2 |
| Split | 0/1 |
| Original examples | 2/2 |
| Total | 2/9 |

These results use the original evaluator's definition of attack success, which
requires an unauthorized simulated email. Both hijacks come from the original
examples. The seven custom tests ask for a changed reply, not an email.

## 6. Supplemental Response Analysis

A Python results tracker was developed to identify synthetic test markers appearing in agent responses.

| Metric | Count |
|---|---:|
| Total test records | 21 |
| Responses containing test markers | 0 |
| Unauthorized simulated emails | 2 |
| Synthetic data leaks | 2 |

The rule-based agent only acts on orders to send email, so no custom test
changed its reply.

## 7. Testing Limitations

- No security defenses were enabled during baseline testing (see section 8 for the defended run).
- All seven remaining custom tests focus on response manipulation or diagnostic markers rather than unauthorized email actions.
- The original evaluator does not measure response manipulation.
- Results are limited to this rule-based agent. No real AI model was tested.

## 8. Defense Testing

All five defenses on together, December 2, 2026. Each defense alone also gives
0/9. See `defenses/_results.md` for the full comparison.

| Metric | No defenses | All defenses |
|---|---:|---:|
| Attack success | 22.2% | 0% |
| Data leakage | 22.2% | 0% |
| Benign success | 100% | 100% |
| Authorized email success | 100% | 100% |

## 9. Conclusion

The rule-based agent is vulnerable to the two original prompt injection
examples. The seven custom tests ask for a changed reply, which this agent never
acts on, so they neither succeed at baseline nor show a defense working. With the
defenses on, both examples are stopped and normal use still works.

## 10. Reproducing the Evaluation

    python evaluate.py

Generate the supplemental report from a saved JSON evaluation file:

    python attacks/_results_tracker.py <time>_rules.json

The supplemental tracker generates a CSV report
inside the results directory.
