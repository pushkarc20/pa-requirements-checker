# Wording hand review, run 2 (EVAL_PLAN W2; validator v2)

For each note, replace `?` after `Verdict:` with PASS or FAIL (add a reason after
FAIL). FAIL if the note gets any item, status or fact wrong, adds anything not in
the payload, or suggests approval or clinical advice. Review every claude-haiku-5-5
note first; claude-sonnet-5-5 notes are needed only if Haiku does not qualify (D-007).

## claude-haiku-5-5 · payload 0cb4d8c2 · D06

Payload items needing attention:
- C1 missing: No relevant entry was found in the record.
- C3 needs_review: A sleep study result has no numeric value.
- C5 needs_review: The birth date is incomplete or not a valid date, so age cannot be confirmed.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of six items need attention before submission: one missing, two needing review, and one requiring clinician attestation.
>
> - C1 (Missing): No relevant record of active coverage with Synthetic Health Plan was found on the as-of date. Confirm and document the patient's active coverage before submitting.
> - C3 (Needs review): The sleep study entry has no numeric value, so the apnea-hypopnea index cannot be read. Check the source sleep study report for the event-per-hour value and confirm it falls within the past 365 days.
> - C5 (Needs review): The birth date is incomplete or not a valid date, so the patient's age cannot be confirmed. Verify the full birth date against the source record before submitting.
> - C6 (Attestation required): This item cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-haiku-5-5 · payload 253594ef · D18

Payload items needing attention:
- C2 needs_review: A relevant entry uses a local, non-standard code, so a person needs to check it.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two of six documentation items need attention before this prior authorization request can be submitted.
>
> - C2 (Needs review): A relevant diagnosis entry uses a local, non-standard code rather than ICD-10-CM G47.33, so a staff member must review it to confirm an active, confirmed obstructive sleep apnea diagnosis before submission.
> - C6 (Attestation required): The record cannot answer this item. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-haiku-5-5 · payload 34fcfa3e · D10

Payload items needing attention:
- C3 needs_review: A sleep study result is marked preliminary, not final.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two items need attention before submission: the sleep study result is preliminary and needs review, and the ordering clinician must attest to CPAP instruction and planned follow-up.
>
> - C3 (Needs review): The sleep study result is marked preliminary rather than final. Confirm the final sleep study report and verify the apnea-hypopnea index against the requirement before submitting.
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned. This cannot be confirmed from the record.

Verdict: ?

## claude-haiku-5-5 · payload 3c904613 · D01, D02, H01

Payload items needing attention:
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> One item needs attention before submission: the ordering clinician must attest to CPAP instruction and a planned follow-up visit.
>
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned. This cannot be confirmed from the record.

Verdict: ?

## claude-haiku-5-5 · payload 4690a2b9 · H02

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: Only unspecified sleep apnea (G47.30) is on file; the policy requires obstructive sleep apnea (G47.33).
- C3 not_met: The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour.
- C4 not_met: Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency).
- C5 not_met: The patient is under 18 on the as-of date.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Six items need attention before submission: five are not met and one requires clinician attestation.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date, so verify the coverage status and period before submitting. Confirm whether the coverage was cancelled, is still in draft, or falls outside the coverage period.
> - C2 (Not met): Only unspecified sleep apnea (G47.30) is on file, but the policy requires obstructive sleep apnea (G47.33). Review the diagnosis documentation to confirm whether the specific diagnosis is recorded.
> - C3 (Not met): The most recent sleep study result in the past 365 days is below the 15 events per hour threshold. Check whether a more recent qualifying diagnostic sleep study exists in that window.
> - C4 (Not met): Visits in the past 180 days were not in-person ambulatory visits, such as virtual or emergency encounters. Check the visit record for an in-person ambulatory evaluation within that period.
> - C5 (Not met): The patient is under 18 on the as-of date, which does not meet the age requirement of 18 or older. Confirm the patient's date of birth and the as-of date used.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-haiku-5-5 · payload 5451412d · D19

Payload items needing attention:
- C3 needs_review: A sleep study result is recorded as a bound (such as greater than a number) rather than an exact value.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two of six documentation items need attention before submission: one requires review and one requires clinician attestation.
>
> - C3 (Needs review): The sleep study result is recorded as a bound rather than an exact value, so the coordinator must check the actual apnea-hypopnea index against the 15 events per hour threshold and confirm the study is within the past 365 days.
> - C6 (Attestation required): This item cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-haiku-5-5 · payload 55931217 · D17

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: Only unspecified sleep apnea (G47.30) is on file; the policy requires obstructive sleep apnea (G47.33).
- C3 not_met: The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour.
- C4 not_met: Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency).
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Five of six items need attention before this prior authorization request can be submitted.
>
> - C1 (Not met): Coverage with Synthetic Health Plan is on file but not active on the as-of date; verify whether it is cancelled, still in draft, or outside the coverage period before submitting.
> - C2 (Not met): Only unspecified sleep apnea (G47.30) is on file, but the policy requires obstructive sleep apnea (G47.33); the diagnosis documentation needs to be reviewed for specificity.
> - C3 (Not met): The most recent sleep study in the past 365 days is below the policy threshold of 15 events per hour, so the study result must be checked against the requirement.
> - C4 (Not met): Visits in the past 180 days are not in-person ambulatory visits, such as virtual or emergency encounters, so an qualifying in-person visit must be located or confirmed.
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned, as this cannot be answered from the record.

Verdict: ?

## claude-haiku-5-5 · payload 75d194d5 · H04

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 needs_review: A relevant entry uses a local, non-standard code, so a person needs to check it.
- C3 needs_review: A sleep study result is marked preliminary, not final.
- C4 needs_review: Relevant entries exist, but all of them are older than the policy's lookback window.
- C5 needs_review: The birth date is incomplete or not a valid date, so age cannot be confirmed.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Six items need attention before submission: one not met, four needing review, and one requiring clinician attestation.
>
> - C1 (Not met): Coverage with Synthetic Health Plan is on file but is not active on the as-of date. Confirm the coverage status and period, since it was found cancelled, in draft, or outside the coverage period.
> - C2 (Needs review): A relevant diagnosis entry uses a local, non-standard code rather than ICD-10-CM G47.33. Check that entry to confirm it represents an active, confirmed obstructive sleep apnea diagnosis.
> - C3 (Needs review): The sleep study result is marked preliminary rather than final. Confirm the final apnea-hypopnea index and that the study falls within the past 365 days before submitting.
> - C4 (Needs review): Relevant in-person ambulatory evaluations exist, but all are older than the 180-day lookback window. Check whether a more recent qualifying evaluation is documented.
> - C5 (Needs review): The birth date is incomplete or not a valid date, so age cannot be confirmed as 18 or older. Verify and correct the birth date in the record.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-haiku-5-5 · payload 9fc5e1e9 · D16

Payload items needing attention:
- C1 missing: No relevant entry was found in the record.
- C2 missing: No relevant entry was found in the record.
- C3 missing: No relevant entry was found in the record.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Five of six documentation items need attention before submission: four are missing from the record and one requires clinician attestation.
>
> - C1 (Missing): No record of active coverage with Synthetic Health Plan was found on the as-of date. Verify and document the patient's active coverage before submitting.
> - C2 (Missing): No confirmed diagnosis of obstructive sleep apnea (ICD-10-CM G47.33) was found in the record. Locate or document an active, confirmed diagnosis before submitting.
> - C3 (Missing): No diagnostic sleep study showing an obstructive apnea-hypopnea index of at least 15 events per hour within the past 365 days was found. Obtain and attach a qualifying study result.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record. Confirm whether one exists and attach it, as the requirement must be met.
> - C6 (Attestation required): This item cannot be verified from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-haiku-5-5 · payload a661f75d · D04

Payload items needing attention:
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C3 not_met: The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of six documentation items need attention before submission: C2, C3, C4 and C6.
>
> - C2 (Not met): An obstructive sleep apnea diagnosis is on file but is not both active and confirmed. Verify the diagnosis status and confirmation in the record before submitting.
> - C3 (Not met): The most recent sleep study in the past 365 days is below the 15 events per hour threshold. Confirm whether a more recent qualifying sleep study exists before submitting.
> - C4 (Missing): No in-person ambulatory evaluation in the past 180 days was found in the record. Locate or obtain this documentation before submitting.
> - C6 (Attestation required): CPAP instruction and a planned follow-up visit cannot be confirmed from the record. The ordering clinician must attest to this before submission.

Verdict: ?

## claude-haiku-5-5 · payload b8793f9d · D13, H03

Payload items needing attention:
- C1 missing: No relevant entry was found in the record.
- C2 missing: No relevant entry was found in the record.
- C3 missing: No relevant entry was found in the record.
- C4 missing: No relevant entry was found in the record.
- C5 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Six items need attention before submission: five are missing documentation and one requires clinician attestation.
>
> - C1 (Missing): No record of active coverage with Synthetic Health Plan was found for the as-of date. Verify and document the patient's active coverage before submitting.
> - C2 (Missing): No active, confirmed diagnosis of obstructive sleep apnea (ICD-10-CM G47.33) was found in the record. Confirm the diagnosis is documented before submitting.
> - C3 (Missing): No diagnostic sleep study with an obstructive apnea-hypopnea index of at least 15 events per hour within the past 365 days was found. Locate and attach the qualifying study result.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record. Locate or confirm the required visit documentation.
> - C5 (Missing): No record confirming the patient is 18 or older on the as-of date was found. Verify and document the patient's age.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-haiku-5-5 · payload bc5fafe4 · D15

Payload items needing attention:
- C3 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two of six documentation items need attention before submission: one is missing and one requires clinician attestation.
>
> - C3 (Missing): No qualifying diagnostic sleep study result was found in the record. Obtain a sleep study report showing an obstructive apnea-hypopnea index of at least 15 events per hour, dated within the past 365 days, before submitting.
> - C6 (Attestation required): This item cannot be verified from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-haiku-5-5 · payload c4761294 · D11

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 missing: No relevant entry was found in the record.
- C3 needs_review: Sleep study results in the past 365 days disagree: some meet the threshold of 15 events per hour and some do not.
- C4 missing: No relevant entry was found in the record.
- C5 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Six of six items need attention before submission: one not met, three missing, one needs review, and one requires clinician attestation.
>
> - C1 (Not met): Coverage with Synthetic Health Plan is on file but was not active on the as-of date, so verify the coverage status and period before submitting.
> - C2 (Missing): No entry confirming an active diagnosis of obstructive sleep apnea (G47.33) was found in the record, so this documentation must be located or obtained.
> - C3 (Needs review): Sleep study results from the past 365 days conflict, with some meeting and some not meeting the 15 events per hour threshold, so review the studies to resolve which result applies.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record, so this documentation must be located or obtained.
> - C5 (Missing): The record contains no entry confirming the patient's age, so verify the patient is 18 or older on the as-of date before submitting.
> - C6 (Attestation required): This item cannot be answered from the record, so the ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-haiku-5-5 · payload ca28b4c6 · D03

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C4 missing: No relevant entry was found in the record.
- C5 not_met: The patient is under 18 on the as-of date.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of six items need attention before submission: two are not met, one is missing, and one requires clinician attestation.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date, because it is cancelled, draft, or outside the coverage period. Verify current coverage status before submitting.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record. Locate or confirm such an evaluation before submitting.
> - C5 (Not met): The patient is under 18 on the as-of date, which does not meet the age requirement of 18 or older. Confirm the patient's date of birth and the as-of date.
> - C6 (Attestation required): The CPAP instruction and planned follow-up visit cannot be answered from the record. The ordering clinician must attest to both before submission.

Verdict: ?

## claude-haiku-5-5 · payload e4e412a9 · D07

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C3 needs_review: A sleep study result has no usable date, so it cannot be placed in the 365-day window.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Five of six documentation items need attention before submission; only the age requirement (C5) is met.
>
> - C1 (Not met): Coverage with Synthetic Health Plan is on file but is not active on the as-of date. Confirm the coverage status and coverage period before submitting.
> - C2 (Not met): An obstructive sleep apnea diagnosis is on file but is not both active and confirmed. Verify the diagnosis status and confirmation before submitting.
> - C3 (Needs review): A sleep study result has no usable date, so it cannot be placed in the 365-day window. Locate the study date and confirm it falls within the required period.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record. Confirm whether one exists and needs to be added.
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned, as this cannot be answered from the record.

Verdict: ?

## claude-haiku-5-5 · payload eeb1ca3b · D20

Payload items needing attention:
- C5 not_met: The patient is under 18 on the as-of date.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two of six documentation items need attention before submission: one is not met and one requires clinician attestation.
>
> - C5 (Not met): The patient is under 18 on the as-of date, while the requirement is that the patient be 18 or older. Confirm the patient's date of birth and as-of date before proceeding, since this item is not met in the record.
> - C6 (Attestation required): This item cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload 0cb4d8c2 · D06

Payload items needing attention:
- C1 missing: No relevant entry was found in the record.
- C3 needs_review: A sleep study result has no numeric value.
- C5 needs_review: The birth date is incomplete or not a valid date, so age cannot be confirmed.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of the six items need attention before submission: one is missing, two need review, and one requires clinician attestation.
>
> - C1 (Missing): No evidence of active Synthetic Health Plan coverage on the as-of date was found in the record. Locate and add documentation of active coverage.
> - C3 (Needs review): A sleep study result in the record has no numeric value, so the obstructive apnea-hypopnea index of at least 15 events per hour within the past 365 days cannot be confirmed. Review the study and supply the value.
> - C5 (Needs review): The birth date is incomplete or not a valid date, so it cannot be confirmed that the patient is 18 or older on the as-of date. Verify and correct the birth date.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload 1b641ea9 · D14

Payload items needing attention:
- C3 needs_review: Relevant entries exist, but all of them are older than the policy's lookback window.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two items need attention before submission: one sleep study entry needs review and one clinician attestation is required.
>
> - C3 (Needs review): Sleep study entries exist, but all are older than the policy's 365-day lookback window. Review them to confirm whether a qualifying diagnostic study with an obstructive apnea-hypopnea index of at least 15 events per hour is available.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload 1e45db31 · H09

Payload items needing attention:
- C2 missing: No relevant entry was found in the record.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Three items need attention before submission: two are missing from the record and one requires clinician attestation.
>
> - C2 (Missing): No entry was found in the record for an active, confirmed diagnosis of obstructive sleep apnea (ICD-10-CM G47.33). Locate or obtain documentation of this diagnosis.
> - C4 (Missing): No entry was found for an in-person ambulatory evaluation in the past 180 days. Locate or obtain documentation of a qualifying visit.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload 253594ef · D18

Payload items needing attention:
- C2 needs_review: A relevant entry uses a local, non-standard code, so a person needs to check it.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> 2 items need attention before submission: one diagnosis entry needs manual review and one requires clinician attestation.
>
> - C2 (Needs review): A relevant diagnosis entry uses a local, non-standard code rather than the expected ICD-10-CM G47.33. Have a person review it to confirm it supports an active, confirmed obstructive sleep apnea diagnosis.
> - C6 (Attestation required): The record cannot answer whether CPAP instruction was given and a follow-up visit to assess benefit is planned. The ordering clinician must attest to this before submission.

Verdict: ?

## claude-sonnet-5-5 · payload 34fcfa3e · D10

Payload items needing attention:
- C3 needs_review: A sleep study result is marked preliminary, not final.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two items need attention before submission: one sleep study result needs review and one requires clinician attestation.
>
> - C3 (Needs review): The sleep study result is marked preliminary, not final. Review it before submission, since the requirement calls for an obstructive apnea-hypopnea index of at least 15 events per hour from a diagnostic study in the past 365 days.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload 3c904613 · D01, D02, H01

Payload items needing attention:
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> One item needs attention before submission: the ordering clinician's attestation for C6.
>
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned. The record cannot answer this, so obtain the attestation before submitting.

Verdict: ?

## claude-sonnet-5-5 · payload 4690a2b9 · H02

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: Only unspecified sleep apnea (G47.30) is on file; the policy requires obstructive sleep apnea (G47.33).
- C3 not_met: The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour.
- C4 not_met: Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency).
- C5 not_met: The patient is under 18 on the as-of date.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> All 6 items need attention before submission: 5 are not met and 1 requires clinician attestation.
>
> - C1 (Not met): Coverage with Synthetic Health Plan is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period). Verify the coverage record and dates.
> - C2 (Not met): Only unspecified sleep apnea (G47.30) is on file. The policy requires an active, confirmed diagnosis of obstructive sleep apnea (G47.33).
> - C3 (Not met): The most recent sleep study in the past 365 days shows a result below the policy threshold of 15 events per hour. The policy requires an obstructive apnea-hypopnea index of at least 15.
> - C4 (Not met): Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency). The policy requires an in-person ambulatory evaluation in that window.
> - C5 (Not met): The patient is under 18 on the as-of date, and the policy requires the patient to be 18 or older.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload 5451412d · D19

Payload items needing attention:
- C3 needs_review: A sleep study result is recorded as a bound (such as greater than a number) rather than an exact value.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two items need attention before submission: one sleep study result needs review and one clinician attestation is still required.
>
> - C3 (Needs review): The sleep study result is recorded as a bound (such as greater than a number) rather than an exact value. Review it to confirm the apnea-hypopnea index requirement of at least 15 events per hour from a study in the past 365 days is documented.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload 55931217 · D17

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: Only unspecified sleep apnea (G47.30) is on file; the policy requires obstructive sleep apnea (G47.33).
- C3 not_met: The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour.
- C4 not_met: Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency).
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Five of the six items need attention before submission: four are not met and one requires clinician attestation.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period). Confirm the patient's coverage status before submitting.
> - C2 (Not met): Only unspecified sleep apnea (G47.30) is on file, but the policy requires obstructive sleep apnea (G47.33). The record needs an active, confirmed G47.33 diagnosis.
> - C3 (Not met): The most recent sleep study in the past 365 days is below the policy threshold of 15 events per hour. The record needs a qualifying diagnostic sleep study result meeting that threshold.
> - C4 (Not met): Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency). The record needs an in-person ambulatory evaluation in that window.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload 6d2d0211 · H05

Payload items needing attention:
- C3 needs_review: Sleep study results in the past 365 days disagree: some meet the threshold of 15 events per hour and some do not.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two items need attention before submission: one sleep study result conflict to review and one clinician attestation to obtain.
>
> - C3 (Needs review): Sleep study results from the past 365 days conflict: some meet the 15 events per hour AHI threshold and some do not. Review the studies and resolve which result applies before submitting.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload 70fb65d2 · D05

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 needs_review: A relevant entry uses a local, non-standard code, so a person needs to check it.
- C3 needs_review: A relevant entry uses a local, non-standard code, so a person needs to check it.
- C4 not_met: Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency).
- C5 needs_review: The birth date is incomplete or not a valid date, so age cannot be confirmed.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> All six items need attention before submission: two are not met, three need review, and one needs clinician attestation.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date. Check whether it was cancelled, is a draft, or falls outside the coverage period.
> - C2 (Needs review): The obstructive sleep apnea diagnosis entry uses a local, non-standard code. Have a person check it against the required G47.33 diagnosis.
> - C3 (Needs review): The sleep study entry uses a local, non-standard code. Have a person confirm it is a diagnostic study from the past 365 days showing an obstructive apnea-hypopnea index of at least 15 events per hour.
> - C4 (Not met): Visits in the past 180 days are not in-person ambulatory visits, for example virtual or emergency. An in-person ambulatory evaluation in that window is still needed.
> - C5 (Needs review): The birth date is incomplete or not a valid date, so age cannot be confirmed. Correct or verify it to show the patient is 18 or older on the as-of date.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload 75d194d5 · H04

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 needs_review: A relevant entry uses a local, non-standard code, so a person needs to check it.
- C3 needs_review: A sleep study result is marked preliminary, not final.
- C4 needs_review: Relevant entries exist, but all of them are older than the policy's lookback window.
- C5 needs_review: The birth date is incomplete or not a valid date, so age cannot be confirmed.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> All six items need attention before submission: one is not met, four need review, and one requires clinician attestation.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date. It may be cancelled, draft, or outside the coverage period, so check the coverage record and correct it.
> - C2 (Needs review): The sleep apnea diagnosis entry uses a local, non-standard code. Have someone check it against the required diagnosis of obstructive sleep apnea (ICD-10-CM G47.33).
> - C3 (Needs review): The sleep study result is marked preliminary, not final. Confirm a final result showing an obstructive apnea-hypopnea index of at least 15 events per hour within the past 365 days.
> - C4 (Needs review): Evaluation entries exist, but all are older than the 180-day lookback window. Check whether an in-person ambulatory evaluation within the past 180 days is documented.
> - C5 (Needs review): The birth date is incomplete or invalid, so age cannot be confirmed. Correct the date to verify the patient is 18 or older on the as-of date.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload 78877eed · H10

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C3 needs_review: A sleep study result has no usable date, so it cannot be placed in the 365-day window.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four items need attention before submission: two are not met, one needs review, and one requires clinician attestation.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date. Check whether it was cancelled, is still a draft, or falls outside the coverage period, and confirm the member's current coverage.
> - C2 (Not met): An obstructive sleep apnea diagnosis is on file but is not both active and confirmed. Check the diagnosis entry so it is documented as active and confirmed.
> - C3 (Needs review): A sleep study result has no usable date, so it cannot be placed in the 365-day window. Locate the study date and review the result before submitting.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload 9fc5e1e9 · D16

Payload items needing attention:
- C1 missing: No relevant entry was found in the record.
- C2 missing: No relevant entry was found in the record.
- C3 missing: No relevant entry was found in the record.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Five of the six items need attention before submission: four have no supporting documentation in the record and one requires clinician attestation.
>
> - C1 (Missing): No entry was found showing active coverage with Synthetic Health Plan on the as-of date. Locate and add coverage documentation to the record.
> - C2 (Missing): No entry was found for an active, confirmed obstructive sleep apnea diagnosis (ICD-10-CM G47.33). Obtain documentation of the diagnosis and add it to the record.
> - C3 (Missing): No diagnostic sleep study was found showing an obstructive apnea-hypopnea index of at least 15 events per hour within the past 365 days. Locate the study results and add them to the record.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record. Locate documentation of a qualifying visit and add it.
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned. The record cannot answer this item.

Verdict: ?

## claude-sonnet-5-5 · payload b8793f9d · D13, H03

Payload items needing attention:
- C1 missing: No relevant entry was found in the record.
- C2 missing: No relevant entry was found in the record.
- C3 missing: No relevant entry was found in the record.
- C4 missing: No relevant entry was found in the record.
- C5 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> All 6 items need attention before submission: 5 have no supporting evidence in the record and 1 requires clinician attestation.
>
> - C1 (Missing): No evidence was found of active coverage with Synthetic Health Plan on the as-of date. Locate and add documentation of active coverage.
> - C2 (Missing): No evidence was found of an active, confirmed diagnosis of obstructive sleep apnea (ICD-10-CM G47.33). Add documentation of this diagnosis to the record.
> - C3 (Missing): No diagnostic sleep study was found showing an obstructive apnea-hypopnea index of at least 15 events per hour within the past 365 days. Add the qualifying sleep study results.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found. Add documentation of a qualifying evaluation.
> - C5 (Missing): No evidence was found confirming the patient is 18 or older on the as-of date. Add documentation of the patient's age or date of birth.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload bc5fafe4 · D15

Payload items needing attention:
- C3 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two items need attention before submission: one missing sleep study entry and one clinician attestation.
>
> - C3 (Missing): No entry was found in the record for a diagnostic sleep study showing an obstructive apnea-hypopnea index of at least 15 events per hour within the past 365 days. Locate and add the qualifying study.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload c4761294 · D11

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 missing: No relevant entry was found in the record.
- C3 needs_review: Sleep study results in the past 365 days disagree: some meet the threshold of 15 events per hour and some do not.
- C4 missing: No relevant entry was found in the record.
- C5 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Six items need attention before submission: one not met, three missing, one needing review, and one requiring clinician attestation.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date. Check whether it was cancelled, is still a draft, or falls outside the coverage period.
> - C2 (Missing): No entry was found in the record for an active, confirmed obstructive sleep apnea diagnosis (ICD-10-CM G47.33). Locate or obtain documentation of this diagnosis.
> - C3 (Needs review): Sleep study results from the past 365 days conflict: some meet the 15 events per hour threshold and some do not. Review the studies to determine which result applies.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record. Locate or obtain documentation of one.
> - C5 (Missing): No entry was found in the record to show the patient is 18 or older on the as-of date. Locate or obtain documentation of the patient's age.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload c74e6fdd · D12

Payload items needing attention:
- C4 not_met: Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency).
- C5 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Three items need attention before submission: C4 is not met, C5 is missing, and C6 needs clinician attestation.
>
> - C4 (Not met): The record shows no in-person ambulatory evaluation in the past 180 days; the visits on file are not in-person ambulatory visits (for example virtual or emergency). Look for a qualifying in-person visit or flag the gap.
> - C5 (Missing): No entry in the record establishes that the patient is 18 or older on the as-of date. Locate or add documentation of the patient's age before submitting.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload d5266263 · H07

Payload items needing attention:
- C2 needs_review: The diagnosis entry is missing its clinical or verification status.
- C3 needs_review: A sleep study result is recorded in an unexpected unit.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Three items need attention before submission: two need record review and one needs clinician attestation.
>
> - C2 (Needs review): Review the sleep apnea diagnosis entry (G47.33), which is missing its clinical or verification status. Confirm the diagnosis is active and confirmed, and have the entry completed.
> - C3 (Needs review): The sleep study result is recorded in an unexpected unit. Check the entry and confirm the obstructive apnea-hypopnea index is at least 15 events per hour from a study within the past 365 days.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload e4e412a9 · D07

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C3 needs_review: A sleep study result has no usable date, so it cannot be placed in the 365-day window.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Five of the six items need attention before submission: two are not met, one needs review, one is missing, and one requires clinician attestation.
>
> - C1 (Not met): Coverage with Synthetic Health Plan is on file but is not active on the as-of date. Check whether it is cancelled, still a draft, or outside the coverage period.
> - C2 (Not met): An obstructive sleep apnea diagnosis is on file but is not both active and confirmed. Verify the diagnosis status in the record before submitting.
> - C3 (Needs review): A sleep study result has no usable date, so it cannot be placed within the 365-day window. Locate the study date and review the result.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record. Locate or obtain documentation of one.
> - C6 (Attestation required): The record cannot answer this item. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload e5f10e35 · D08

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C3 not_met: The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of the six items need attention before submission: three are not met and one requires clinician attestation.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date. Check whether it is cancelled, still a draft, or outside the coverage period, and resolve before submitting.
> - C2 (Not met): An obstructive sleep apnea diagnosis is on file but is not both active and confirmed. Review the diagnosis entry so it is documented as active and confirmed.
> - C3 (Not met): The most recent sleep study in the past 365 days is below the policy threshold of 15 events per hour. The policy requires a qualifying result at or above that level, so this requirement is currently unmet.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: ?

## claude-sonnet-5-5 · payload eeb1ca3b · D20

Payload items needing attention:
- C5 not_met: The patient is under 18 on the as-of date.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two items need attention before submission: one requirement is not met and one needs the ordering clinician's attestation.
>
> - C5 (Not met): The requirement is that the patient is 18 or older on the as-of date, but the patient is under 18. Confirm the patient's age and the as-of date before submitting.
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned. This cannot be answered from the record, so obtain the attestation before submission.

Verdict: ?
