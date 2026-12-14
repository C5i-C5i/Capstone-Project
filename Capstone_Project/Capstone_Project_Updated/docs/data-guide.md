# Synthetic survey data: the two-minute explanation

## Business story

A fictional research team sends surveys to understand service satisfaction. Judges can ask how many eligible invitations were completed, compare completion rates over time or across regions, and inspect satisfaction scores. The app cannot establish causes, forecast outcomes or answer revenue questions because those facts are not in the data.

This is a **synthetic prototype**, not a connection to customer or production records. We retained the existing SQLite snapshot rather than replacing it for the presentation. Seed 42 and fixed reference date October 1, 2026 produce coverage from January 1 through September 30, 2026. The exclusive coverage end is October 1, 00:00 UTC. Nothing here claims to be current November survey data.

## Tables and relationships

The judge-facing story needs only invitations, their responses and satisfaction answers. Supporting lookup tables make joins unambiguous; participants contain fictional labels rather than personal details.

| Table | Rows checked November 11 | Purpose and important columns |
| --- | --- | --- |
| participants | 800 | Fabricated participant IDs and `synthetic_label`; no names/emails |
| invitations | 2,400 | One participant/survey invitation: `invitation_id`, `participant_id`, `survey_id`, `region_code`, `invited_at`, `eligible` |
| responses | 1,800 | At most one response per invitation: `response_id`, unique `invitation_id`, `status`, `started_at`, `completed_at` |
| answers | 4,738 | One answer per response/question: `response_id`, `question_id`, nullable score from 1 to 5 |
| surveys | 8 | Survey IDs and fictional labels |
| questions | 24 | Survey/question identity and item key; one satisfaction item per survey |
| regions | 4 | `east`, `north`, `south`, `west` lookup codes |
| dataset_metadata | 1 | Synthetic flag, seed, schema/generator version, fixed dates and logical digest |

```mermaid
erDiagram
    participants ||--o{ invitations : receives
    surveys ||--o{ invitations : sends
    regions ||--o{ invitations : segments
    invitations ||--o| responses : receives
    surveys ||--o{ questions : contains
    responses ||--o{ answers : contains
    questions ||--o{ answers : identifies
```

Primary/foreign keys, unique response/answer constraints and cross-survey checks prevent double counting. The actual foreign-key check returned zero violations. Missing answers, partial responses and late completions are deliberate edge cases. The [schema spec](../specs/data-and-schema.md) contains the full constraints; the serving database is [synthetic.sqlite](../data/synthetic.sqlite).

## Five business metrics, plus approved comparisons

All definitions below are version 1 with recorded data-owner approvals. Counts, rates, means and comparisons still resolve current approval at execution; a Markdown description cannot authorize a changed definition.

| Approved metric | Plain-language meaning | Formula |
| --- | --- | --- |
| Eligible invitations | Eligible invitations sent in the selected period, survey and optional region | Count eligible invitation IDs |
| Completed responses | Eligible invitations with a completed response before the selected period ends | Count eligible invitations whose response is completed before the exclusive end |
| Completion rate | Share of eligible invitations completed before period end | 100 × completed responses ÷ eligible invitations |
| Valid satisfaction responses | Eligible completed responses with a nonmissing valid satisfaction score | Count completed responses with a valid score |
| Mean satisfaction | Average valid satisfaction score, on the 1–5 scale | Sum of valid scores ÷ valid satisfaction responses |
| Period change | Observed current-period value minus the explicitly selected baseline | Unrounded current value − unrounded baseline value |
| Segment change | Observed difference between explicitly selected segments | Unrounded current-segment value − unrounded baseline-segment value |

Periods use invitation dates in UTC, start inclusive/end exclusive. A completion must occur before the period's exclusive end. Ineligible invitations are excluded. Partial/late completions do not count as completed. Missing satisfaction scores are excluded from satisfaction counts and means.

Counts remain integer zero for a valid empty cohort. Empty ratios/means are **No data**, never invented zero. Rates/means and applicable differences use HALF_UP rounding at final display, to two decimal places. Completion-rate differences are **percentage points**, not relative percent growth. Regional rates and means do not add to an aggregate rate.

Current recorded approvals are in [events.jsonl](../knowledge/catalog/events.jsonl) and the selected immutable catalog is identified by [current.json](../knowledge/catalog/current.json). There are no proposed extra metrics advertised as approved. A new meaning/version stays draft until the owner approves its exact digest. Revenue, forecasting and causal attribution are outside the approved scope.

## Questions for the panel

Select Survey 1, September 2026, all regions:

- “What was the completion rate for Survey 1 in September 2026?” → completion rate.
- “Show satisfaction mean by region for Survey 1 in September 2026.” → grouped mean satisfaction.
- “Compare completion rate for Survey 1 in September 2026 against August 2026.” → period change with operand lineage.
- “What caused the satisfaction score to change?” → refusal of causal attribution.

Without dates or a selected explicit context, a question such as “What is the completion rate?” needs clarification. The guided controls demonstrate explicit approved plans without interpreting arbitrary text; their “No model call” label keeps them separate from live AI evidence.
