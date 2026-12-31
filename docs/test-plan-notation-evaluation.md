# Test-Plan Notation Evaluation: EARS and Gherkin

Status: **Accepted by QA lead `Hesteban` on 2026-12-30. Implemented as the presentation convention recorded in P-15; actual Gherkin generation remains separately authorized.**

## Context

Behavioral ACs may use optional EARS wording under P-05 in the [Delivery Plan](pilot-plan.md). This note evaluates whether that wording should continue through test plans when scenarios may later be converted to Gherkin. The [Core Process & Contract Specification](qa-ai-sdlc-spec.md) remains authoritative.

## Conclusion

Keep optional EARS normalization at the **AC layer**. Normalize test-plan scenarios toward **Gherkin-friendly Given/When/Then language**, while retaining their structured fields. Do not require EARS throughout the test plan or maintain a second EARS rendering of every scenario.

If Gherkin generation is separately authorized later, derive it from the approved scenario structure rather than by parsing EARS prose.

## Rationale

- **EARS expresses requirements:** what the system *shall* do.
- **Test scenarios express verification:** which conditions to arrange, which actions to perform, and which observable results to assert.
- **Gherkin expresses scenarios** as `Given / When / Then`.
- Using “the system shall” in test expected results would blur the distinction between the requirement and its test oracle.
- Duplicating each scenario as both EARS and structured steps would add content to review and synchronize without necessarily improving testability or traceability.

The existing test-plan fields already support a direct mapping:

| Test-plan field | Gherkin keyword |
| --- | --- |
| `preconditions` | `Given` |
| `actions` | `When` |
| `expected_results` | `Then` |

## Example

**EARS AC**

> When a user saves a value and reloads it, the system shall preserve the saved value.

**Gherkin-friendly scenario**

```text
Given a synthetic value
When the value is saved and reloaded
Then the reloaded result exposes the saved value
```

The scenario does not repeat the normative “shall”; its final statement is an observable test assertion.

## Points for further evaluation

- Whether Gherkin-friendly wording improves human review without becoming a mandatory syntax.
- Whether the structured fields remain sufficient for deterministic Gherkin conversion.
- Whether generated wording preserves observable expected results and explicit data needs.
- Whether the convention avoids duplicated AC/scenario content and leaves existing approval and traceability gates unchanged.

The accepted implementation changes only the `qa-test-design` guidance and generated scenario presentation. Canonical JSON fields and all approval/traceability gates remain unchanged. Focused tests cover `Given`/`When`/`Then`, additional `And` steps, and byte-stable canonical JSON. No Gherkin files, parser, or execution tooling were added.
