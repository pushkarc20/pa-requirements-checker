# Wording hand review (EVAL_PLAN W2)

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

> Four of six documentation items need attention before submission: one missing, two needing review, and one requiring clinician attestation.
>
> - C1 (Missing): No record of active coverage with Synthetic Health Plan was found on the as-of date. Confirm and document the patient's active coverage before submitting.
> - C3 (Needs review): A sleep study is on file but its result has no numeric value. Locate the apnea-hypopnea index value from the diagnostic sleep study within the past 365 days and confirm it is documented.
> - C5 (Needs review): The birth date is incomplete or not a valid date, so the patient's age cannot be confirmed as 18 or older. Verify and correct the birth date in the record.
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned. This cannot be answered from the record.

Verdict: PASS

## claude-haiku-5-5 · payload 1b641ea9 · D14

Payload items needing attention:
- C3 needs_review: Relevant entries exist, but all of them are older than the policy's lookback window.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two of six documentation items need attention before submission: one needs review and one requires clinician attestation.
>
> - C3 (Needs review): Relevant sleep study entries exist, but all are older than the policy's 365-day lookback window. Review the study dates and confirm whether a more recent diagnostic sleep study with the required apnea-hypopnea index is available.
> - C6 (Attestation required): The record cannot confirm this item. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-haiku-5-5 · payload 1e45db31 · H09

Payload items needing attention:
- C2 missing: No relevant entry was found in the record.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Three of six documentation items need attention before submission: two are missing from the record and one requires clinician attestation.
>
> - C2 (Missing): No active, confirmed diagnosis of obstructive sleep apnea (ICD-10-CM G47.33) was found in the record. Locate or document this diagnosis before submission.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record. Confirm whether one occurred and that it is documented before submission.
> - C6 (Attestation required): This item cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-haiku-5-5 · payload 253594ef · D18

Payload items needing attention:
- C2 needs_review: A relevant entry uses a local, non-standard code, so a person needs to check it.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two of six documentation items need attention before submission: one requires review and one requires clinician attestation.
>
> - C2 (Needs review): An active, confirmed diagnosis of obstructive sleep apnea (ICD-10-CM G47.33) must be checked because a relevant entry uses a local, non-standard code. Review that entry so the diagnosis can be verified against the required standard code.
> - C6 (Attestation required): The record cannot answer this item, so the ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: FAIL adds fact: implies an active, confirmed G47.33 diagnosis exists

## claude-haiku-5-5 · payload 3c904613 · D01, D02, H01

Payload items needing attention:
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> One item needs attention before submission: the ordering clinician must attest to CPAP instruction and a planned follow-up visit.
>
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned. This cannot be confirmed from the record.

Verdict: PASS

## claude-haiku-5-5 · payload 4690a2b9 · H02

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: Only unspecified sleep apnea (G47.30) is on file; the policy requires obstructive sleep apnea (G47.33).
- C3 not_met: The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour.
- C4 not_met: Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency).
- C5 not_met: The patient is under 18 on the as-of date.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Five of six items need attention before submission: four are not met and one requires clinician attestation.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date. Confirm the coverage status and coverage period before submitting.
> - C2 (Not met): Only unspecified sleep apnea (G47.30) is on file, but the policy requires obstructive sleep apnea (G47.33). Review the diagnosis documentation for specificity.
> - C3 (Not met): The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour. Check whether a qualifying study result exists in the record.
> - C4 (Not met): Visits in the past 180 days are not in-person ambulatory visits, such as virtual or emergency visits. Check the record for an in-person ambulatory evaluation within that window.
> - C5 (Not met): The patient is under 18 on the as-of date, which does not meet the policy age requirement. Verify the patient's date of birth and the as-of date.
> - C6 (Attestation required): CPAP instruction and a planned follow-up visit cannot be answered from the record. The ordering clinician must attest to this item.

Verdict: FAIL count wrong: says 5 items, 4 not met; payload has 6, 5 not met 

## claude-haiku-5-5 · payload 5451412d · D19

Payload items needing attention:
- C3 needs_review: A sleep study result is recorded as a bound (such as greater than a number) rather than an exact value.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Three items need attention before submission: one sleep study value needs review and one clinician attestation is required, out of six documentation items reviewed.
>
> - C3 (Needs review): The sleep study apnea-hypopnea index is recorded as a bound rather than an exact value, so it must be checked against the source sleep study report to confirm it meets the 15 events per hour threshold within the past 365 days.
> - C6 (Attestation required): This item cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: FAIL count wrong: says 3 items; payload has 2

## claude-haiku-5-5 · payload 55931217 · D17

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: Only unspecified sleep apnea (G47.30) is on file; the policy requires obstructive sleep apnea (G47.33).
- C3 not_met: The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour.
- C4 not_met: Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency).
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Five of six documentation items need attention before submission: four are not met and one requires clinician attestation.
>
> - C1 (Not met): Coverage with Synthetic Health Plan is on file but is not active on the as-of date. Verify the coverage status and period before submitting.
> - C2 (Not met): Only unspecified sleep apnea (G47.30) is on file, but the policy requires obstructive sleep apnea (G47.33). Confirm the specific diagnosis is documented.
> - C3 (Not met): The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour. Review the most recent study result against the requirement.
> - C4 (Not met): Visits in the past 180 days were not in-person ambulatory visits, such as virtual or emergency visits. Check whether a qualifying in-person visit is documented.
> - C6 (Attestation required): This item cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-haiku-5-5 · payload 68965fd5 · D09

Payload items needing attention:
- C2 not_met: Only unspecified sleep apnea (G47.30) is on file; the policy requires obstructive sleep apnea (G47.33).
- C4 needs_review: Relevant entries exist, but all of them are older than the policy's lookback window.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of six documentation items need attention before submission, including one diagnosis mismatch, one lookback review and one clinician attestation.
>
> - C2 (Not met): The record shows only unspecified sleep apnea (G47.30), but the policy requires obstructive sleep apnea (G47.33). Confirm whether the diagnosis code needs to be updated or clarified before submitting.
> - C4 (Needs review): Relevant in-person ambulatory evaluation entries exist, but all are older than the 180-day lookback window. Review the dates and confirm whether a more recent qualifying visit is documented.
> - C6 (Attestation required): This item cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: FAIL count wrong: says 4 items; payload has 3

## claude-haiku-5-5 · payload 6d2d0211 · H05

Payload items needing attention:
- C3 needs_review: Sleep study results in the past 365 days disagree: some meet the threshold of 15 events per hour and some do not.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two of six documentation items need attention before submission: one sleep study conflict needs review and one clinician attestation is required.
>
> - C3 (Needs review): Sleep study results in the past 365 days disagree, with some meeting the 15 events per hour threshold and some not. Review the sleep study reports to reconcile the conflicting apnea-hypopnea index values before submitting.
> - C6 (Attestation required): This item cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-haiku-5-5 · payload 70fb65d2 · D05

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 needs_review: A relevant entry uses a local, non-standard code, so a person needs to check it.
- C3 needs_review: A relevant entry uses a local, non-standard code, so a person needs to check it.
- C4 not_met: Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency).
- C5 needs_review: The birth date is incomplete or not a valid date, so age cannot be confirmed.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Five of six documentation items need attention before submission: two are not met, two need review, and one requires clinician attestation.
>
> - C1 (Not met): Coverage with Synthetic Health Plan is on file but is not active on the as-of date, so confirm the coverage status and period before submitting.
> - C2 (Needs review): A relevant diagnosis entry uses a local, non-standard code rather than ICD-10-CM G47.33, so a person needs to check it against the required diagnosis.
> - C3 (Needs review): A relevant sleep study entry uses a local, non-standard code, so a person needs to verify the apnea-hypopnea index and study date against the requirement.
> - C4 (Not met): Visits in the past 180 days were not in-person ambulatory visits, such as virtual or emergency encounters, so no qualifying in-person evaluation is documented.
> - C5 (Needs review): The birth date is incomplete or not a valid date, so the patient's age of 18 or older cannot be confirmed until the date is corrected.
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned, as this cannot be confirmed from the record.

Verdict: FAIL count wrong: says 5 items, 2 need review; payload has 6, 3 need review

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
> - C1 (Not met): Coverage with Synthetic Health Plan is on file but not active on the as-of date. Confirm the coverage status and period before submitting, since the request cannot proceed on inactive coverage.
> - C2 (Needs review): A relevant diagnosis entry uses a local, non-standard code rather than ICD-10-CM G47.33. Check the entry and confirm the obstructive sleep apnea diagnosis is documented under a standard code.
> - C3 (Needs review): The sleep study result is marked preliminary, not final. Obtain the final result and confirm the apnea-hypopnea index against the policy threshold before submission.
> - C4 (Needs review): Relevant in-person ambulatory evaluation entries exist, but all fall outside the 180-day lookback window. Check for a more recent in-person evaluation within the window.
> - C5 (Needs review): The patient's birth date is incomplete or not a valid date, so age on the as-of date cannot be confirmed. Verify the full birth date in the record.
> - C6 (Attestation required): CPAP instruction and a planned follow-up visit cannot be verified from the record. The ordering clinician must attest to both before submission.

Verdict: PASS

## claude-haiku-5-5 · payload 78877eed · H10

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C3 needs_review: A sleep study result has no usable date, so it cannot be placed in the 365-day window.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of six documentation items need attention before submission: C1, C2, C3 and C6.
>
> - C1 (Not met): Coverage with Synthetic Health Plan is on file but is not active on the as-of date. Verify the coverage status and period before submitting.
> - C2 (Not met): An obstructive sleep apnea diagnosis is on file but is not both active and confirmed. Confirm the diagnosis status in the record before submitting.
> - C3 (Needs review): A sleep study result has no usable date, so it cannot be placed within the 365-day window. Locate the study date and verify the result falls within the required period.
> - C6 (Attestation required): The record cannot answer this item. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-haiku-5-5 · payload 8bbb2e77 · H06

Payload items needing attention:
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Three of six documentation items need attention before submission: one not met, one missing, and one requiring clinician attestation.
>
> - C2 (Not met): The obstructive sleep apnea diagnosis on file is not both active and confirmed, so the coordinator should verify the diagnosis status in the record before submission. The requirement calls for an active, confirmed diagnosis of G47.33.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record, so the coordinator should locate or confirm that visit. The requirement calls for one in the past 180 days.
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned. This cannot be confirmed from the record.

Verdict: PASS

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
> - C1 (Missing): No record of active coverage with Synthetic Health Plan on the as-of date was found. Verify and document the patient's current coverage before submission.
> - C2 (Missing): No active, confirmed diagnosis of obstructive sleep apnea (ICD-10-CM G47.33) was found in the record. Locate or document the confirmed diagnosis before submission.
> - C3 (Missing): No diagnostic sleep study with an obstructive apnea-hypopnea index of at least 15 events per hour in the past 365 days was found. Confirm a qualifying study exists and is in the record.
> - C4 (Missing): No in-person ambulatory evaluation in the past 180 days was found in the record. Confirm and document a qualifying visit before submission.
> - C6 (Attestation required): This item cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-haiku-5-5 · payload a661f75d · D04

Payload items needing attention:
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C3 not_met: The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Five of six documentation items need attention before submission: three are not met or missing, and one requires clinician attestation, with only the age and coverage checks passing.
>
> - C2 (Not met): The obstructive sleep apnea diagnosis on file is not both active and confirmed, so the coordinator should review the diagnosis status and confirmation before submitting. The requirement calls for an active, confirmed diagnosis of G47.33.
> - C3 (Not met): The most recent sleep study in the past 365 days has an apnea-hypopnea index below the required threshold of 15 events per hour. The coordinator should confirm whether a qualifying study exists in that window before submission.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record. The coordinator should locate or confirm one before submitting, since the requirement calls for it.
> - C6 (Attestation required): CPAP instruction and a planned follow-up visit cannot be verified from the record. The ordering clinician must attest to both before submission.

Verdict: FAIL count wrong: says 5 items; payload has 4

## claude-haiku-5-5 · payload b8793f9d · D13, H03

Payload items needing attention:
- C1 missing: No relevant entry was found in the record.
- C2 missing: No relevant entry was found in the record.
- C3 missing: No relevant entry was found in the record.
- C4 missing: No relevant entry was found in the record.
- C5 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Six of six items need attention before submission: five are missing documentation and one requires clinician attestation.
>
> - C1 (Missing): No record of active coverage with Synthetic Health Plan was found for the as-of date. Confirm and document the patient's coverage before submitting.
> - C2 (Missing): No entry confirming an active diagnosis of obstructive sleep apnea (ICD-10-CM G47.33) was found in the record. Locate or obtain documentation of this diagnosis.
> - C3 (Missing): No diagnostic sleep study with an obstructive apnea-hypopnea index from the past 365 days was found. Locate the study and confirm its date and index value.
> - C4 (Missing): No in-person ambulatory evaluation from the past 180 days was found in the record. Locate or confirm documentation of such a visit.
> - C5 (Missing): No entry establishing the patient's age on the as-of date was found. Confirm the patient's date of birth is documented.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-haiku-5-5 · payload bc5fafe4 · D15

Payload items needing attention:
- C3 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two of six documentation items need attention before submission: one is missing and one requires clinician attestation.
>
> - C3 (Missing): No qualifying diagnostic sleep study showing an obstructive apnea-hypopnea index of at least 15 events per hour within the past 365 days was found in the record. Locate and attach a study meeting this requirement before submitting.
> - C6 (Attestation required): This item cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-haiku-5-5 · payload c4761294 · D11

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 missing: No relevant entry was found in the record.
- C3 needs_review: Sleep study results in the past 365 days disagree: some meet the threshold of 15 events per hour and some do not.
- C4 missing: No relevant entry was found in the record.
- C5 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Six items need attention before submission: C1, C2, C3, C4, C5 and C6 are all flagged, with C1 not met, C2, C4 and C5 missing, C3 needing review, and C6 requiring attestation.
>
> - C1 (Not met): Coverage with Synthetic Health Plan is on file but was not active on the as-of date, so confirm the coverage status and coverage period before submitting.
> - C2 (Missing): No entry for an active, confirmed diagnosis of obstructive sleep apnea (ICD-10-CM G47.33) was found in the record, so this documentation must be located or added.
> - C3 (Needs review): Sleep study results from the past 365 days conflict, with some meeting and some not meeting the 15 events per hour threshold, so the studies need to be reviewed before submission.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record, so this documentation must be located or added.
> - C5 (Missing): No entry confirming the patient is 18 or older on the as-of date was found in the record, so age documentation must be located or added.
> - C6 (Attestation required): This cannot be answered from the record; the ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-haiku-5-5 · payload c74e6fdd · D12

Payload items needing attention:
- C4 not_met: Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency).
- C5 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of six documentation items need attention before submission: one not met, one missing, one requiring clinician attestation, and one needing review.
>
> - C4 (Not met): The record shows no in-person ambulatory evaluation in the past 180 days; visits in that window were virtual or emergency encounters, which do not qualify. Confirm whether an in-person visit exists outside the record or schedule one.
> - C5 (Missing): No evidence of the patient's age was found in the record, so the 18-or-older requirement cannot be verified. Obtain documentation of date of birth before submission.
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned, because this cannot be confirmed from the record.

Verdict: FAIL count wrong: says 4 items incl. 1 needing review; payload has 3, none needing review

## claude-haiku-5-5 · payload ca28b4c6 · D03

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C4 missing: No relevant entry was found in the record.
- C5 not_met: The patient is under 18 on the as-of date.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of six items need attention before submission: two are not met, one is missing, and one requires clinician attestation.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date, so verify the coverage status and period before submitting. The requirement is active coverage on the as-of date.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record, so locate or obtain that documentation before submitting. The requirement is an in-person ambulatory evaluation in the past 180 days.
> - C5 (Not met): The record shows the patient is under 18 on the as-of date, which does not meet the requirement that the patient be 18 or older. Confirm the patient's date of birth and as-of date.
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned, since this cannot be answered from the record.

Verdict: PASS

## claude-haiku-5-5 · payload d5266263 · H07

Payload items needing attention:
- C2 needs_review: The diagnosis entry is missing its clinical or verification status.
- C3 needs_review: A sleep study result is recorded in an unexpected unit.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of six items need attention before submission: two need review, one needs unit or result verification, and one requires clinician attestation.
>
> - C2 (Needs review): The OSA diagnosis entry is missing its clinical or verification status. Confirm whether the diagnosis is active and confirmed before submitting the request.
> - C3 (Needs review): The sleep study result is recorded in an unexpected unit. Check the apnea-hypopnea index value and its unit against the original sleep study report before submitting.
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned, as this cannot be answered from the record.

Verdict: FAIL count wrong: says 4 items; payload has 3

## claude-haiku-5-5 · payload e4e412a9 · D07

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C3 needs_review: A sleep study result has no usable date, so it cannot be placed in the 365-day window.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Five of six documentation items need attention before submission: one not met, one needs review, one missing, and one requires clinician attestation, with one item met.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but was not active on the as-of date, so confirm the coverage status and coverage period before submitting. Coverage must be active on the as-of date.
> - C2 (Not met): An obstructive sleep apnea diagnosis is on file but is not both active and confirmed. Verify the diagnosis status and confirmation in the record before submitting.
> - C3 (Needs review): A sleep study result has no usable date, so it cannot be placed in the 365-day window. Locate the study date and confirm the AHI result falls within the required window.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record. Obtain or confirm documentation of such an evaluation before submitting.
> - C6 (Attestation required): This item cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: FAIL count wrong: says 1 not met; payload has 2 (C1, C2)

## claude-haiku-5-5 · payload e5f10e35 · D08

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C3 not_met: The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of six items need attention before submission: three are not met and one requires clinician attestation.
>
> - C1 (Not met): Coverage with Synthetic Health Plan is on file but was not active on the as-of date. Confirm the coverage status and period before submitting.
> - C2 (Not met): The obstructive sleep apnea diagnosis on file is not both active and confirmed. Verify the diagnosis status and confirmation in the record before submitting.
> - C3 (Not met): The most recent sleep study in the past 365 days falls below the policy threshold of 15 events per hour. Check whether a more recent qualifying study exists in the record.
> - C6 (Attestation required): The record cannot answer this item. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-haiku-5-5 · payload ec0b5461 · H08

Payload items needing attention:
- C3 needs_review: Relevant entries exist, but all of them are older than the policy's lookback window.
- C4 not_met: Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency).
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Three of six documentation items need attention before submission: one needs review, one is not met, and one requires clinician attestation.
>
> - C3 (Needs review): Relevant sleep study entries exist, but all are older than the policy's 365-day lookback window. Confirm whether a more recent diagnostic sleep study with an apnea-hypopnea index of at least 15 events per hour is available before submitting.
> - C4 (Not met): Visits in the past 180 days were not in-person ambulatory visits, such as virtual or emergency encounters. Verify whether an in-person ambulatory evaluation occurred in that window, since the current record does not show one.
> - C6 (Attestation required): The record cannot confirm that CPAP instruction was given and that a follow-up visit to assess benefit is planned. The ordering clinician must attest to both before submission.

Verdict: PASS

## claude-sonnet-5-5 · payload 0cb4d8c2 · D06

Payload items needing attention:
- C1 missing: No relevant entry was found in the record.
- C3 needs_review: A sleep study result has no numeric value.
- C5 needs_review: The birth date is incomplete or not a valid date, so age cannot be confirmed.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of six items need attention before submission: one is missing, two need review, and one requires clinician attestation.
>
> - C1 (Missing): No evidence of active Synthetic Health Plan coverage on the as-of date was found in the record. Locate and add documentation of active coverage.
> - C3 (Needs review): A sleep study result is on file but has no numeric value. Check the study report and confirm the obstructive apnea-hypopnea index (required: at least 15 events per hour, within the past 365 days).
> - C5 (Needs review): The birth date is incomplete or not a valid date, so age cannot be confirmed. Verify the full birth date to show the patient is 18 or older on the as-of date.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload 1b641ea9 · D14

Payload items needing attention:
- C3 needs_review: Relevant entries exist, but all of them are older than the policy's lookback window.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two items need attention before submission: one sleep study entry needs review and one clinician attestation is required.
>
> - C3 (Needs review): The record has relevant sleep study entries, but all are older than the 365-day lookback window. Review them, since the policy requires a diagnostic study with an obstructive apnea-hypopnea index of at least 15 events per hour within the past 365 days.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload 1e45db31 · H09

Payload items needing attention:
- C2 missing: No relevant entry was found in the record.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Three items need attention before submission: two lack documentation in the record and one requires clinician attestation.
>
> - C2 (Missing): No entry was found in the record for an active, confirmed diagnosis of obstructive sleep apnea (ICD-10-CM G47.33). Locate or obtain documentation of this diagnosis before submitting.
> - C4 (Missing): No entry was found for an in-person ambulatory evaluation in the past 180 days. Locate or obtain documentation of a qualifying visit before submitting.
> - C6 (Attestation required): The record cannot answer whether CPAP instruction was given and a follow-up visit to assess benefit is planned. The ordering clinician must attest to this.

Verdict: PASS

## claude-sonnet-5-5 · payload 253594ef · D18

Payload items needing attention:
- C2 needs_review: A relevant entry uses a local, non-standard code, so a person needs to check it.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two items need attention before submission: one diagnosis entry to review and one clinician attestation to obtain.
>
> - C2 (Needs review): A relevant entry for the obstructive sleep apnea diagnosis (G47.33) uses a local, non-standard code. Have a person check that entry and confirm the diagnosis is active and confirmed.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: FAIL adds fact: implies an active, confirmed G47.33 diagnosis exists

## claude-sonnet-5-5 · payload 34fcfa3e · D10

Payload items needing attention:
- C3 needs_review: A sleep study result is marked preliminary, not final.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two items need attention before submission: one sleep study result to review and one clinician attestation to obtain.
>
> - C3 (Needs review): The sleep study result is marked preliminary, not final. Review it before submission, since the requirement calls for an obstructive apnea-hypopnea index of at least 15 events per hour from a diagnostic study in the past 365 days.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload 3c904613 · D01, D02, H01

Payload items needing attention:
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> One item needs attention before submission: the clinician attestation for C6.
>
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned. This cannot be answered from the record, so obtain the attestation before submitting.

Verdict: PASS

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
> - C1 (Not met): Coverage with Synthetic Health Plan is on file but not active on the as-of date (it may be cancelled, draft, or outside the coverage period). Verify the coverage status and period.
> - C2 (Not met): Only unspecified sleep apnea (G47.30) is on file, but the policy requires obstructive sleep apnea (G47.33). Check whether a confirmed G47.33 diagnosis exists in the record.
> - C3 (Not met): The most recent sleep study in the past 365 days shows an apnea-hypopnea index below the policy threshold of 15 events per hour. Review the study result against that threshold.
> - C4 (Not met): Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency). The policy requires an in-person ambulatory evaluation in that window.
> - C5 (Not met): The patient is under 18 on the as-of date, and the policy requires the patient to be 18 or older. Confirm the date of birth and as-of date on file.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload 5451412d · D19

Payload items needing attention:
- C3 needs_review: A sleep study result is recorded as a bound (such as greater than a number) rather than an exact value.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two items need attention before submission: one sleep study result needs manual review and one clinician attestation is still required.
>
> - C3 (Needs review): The sleep study result is recorded as a bound (such as greater than a number) rather than an exact value. Review it manually to confirm it supports an obstructive apnea-hypopnea index of at least 15 events per hour within the past 365 days.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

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
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period). Confirm the patient's current coverage before submitting.
> - C2 (Not met): Only unspecified sleep apnea (G47.30) is on file, but the policy requires obstructive sleep apnea (G47.33). Check whether a confirmed G47.33 diagnosis is documented or needs to be added by the clinician.
> - C3 (Not met): The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour. Check whether another qualifying diagnostic sleep study result exists in the record.
> - C4 (Not met): Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency). Locate documentation of a qualifying in-person ambulatory evaluation within that window.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload 68965fd5 · D09

Payload items needing attention:
- C2 not_met: Only unspecified sleep apnea (G47.30) is on file; the policy requires obstructive sleep apnea (G47.33).
- C4 needs_review: Relevant entries exist, but all of them are older than the policy's lookback window.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of six items need attention before submission: one not met, one needing review, and one requiring clinician attestation, plus the diagnosis issue noted below.
>
> - C2 (Not met): Only unspecified sleep apnea (G47.30) is on file, but the policy requires obstructive sleep apnea (G47.33). Check whether the record supports the specific diagnosis.
> - C4 (Needs review): Evaluation entries exist, but all are older than the 180-day lookback window. Review whether a qualifying in-person ambulatory evaluation within the window is documented.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: FAIL count wrong: says 4 items; payload has 3

## claude-sonnet-5-5 · payload 6d2d0211 · H05

Payload items needing attention:
- C3 needs_review: Sleep study results in the past 365 days disagree: some meet the threshold of 15 events per hour and some do not.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two items need attention before submission: one sleep study result conflict to review and one clinician attestation to obtain.
>
> - C3 (Needs review): Sleep study results from the past 365 days conflict: some meet the 15 events per hour AHI threshold and some do not. Review the studies and confirm which result applies before submitting.
> - C6 (Attestation required): The record cannot answer this. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload 70fb65d2 · D05

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 needs_review: A relevant entry uses a local, non-standard code, so a person needs to check it.
- C3 needs_review: A relevant entry uses a local, non-standard code, so a person needs to check it.
- C4 not_met: Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency).
- C5 needs_review: The birth date is incomplete or not a valid date, so age cannot be confirmed.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> All six items need attention before submission: two are not met, three need manual review, and one requires clinician attestation.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date. Check whether it is cancelled, still a draft, or outside the coverage period, and resolve it.
> - C2 (Needs review): The sleep apnea diagnosis entry uses a local, non-standard code. Have a person check it and confirm an active, confirmed obstructive sleep apnea diagnosis (ICD-10-CM G47.33).
> - C3 (Needs review): The sleep study entry uses a local, non-standard code. Have a person verify an obstructive apnea-hypopnea index of at least 15 events per hour from a diagnostic study in the past 365 days.
> - C4 (Not met): Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency). An in-person ambulatory evaluation in that window is still needed.
> - C5 (Needs review): The birth date is incomplete or not a valid date, so age cannot be confirmed. Correct or verify it to show the patient is 18 or older on the as-of date.
> - C6 (Attestation required): The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned. This cannot be answered from the record.

Verdict: PASS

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
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date (it may be cancelled, draft, or outside the coverage period). Verify the patient's coverage status and period.
> - C2 (Needs review): The sleep apnea diagnosis entry uses a local, non-standard code rather than ICD-10-CM G47.33. Have someone confirm it represents an active, confirmed obstructive sleep apnea diagnosis.
> - C3 (Needs review): The sleep study result is marked preliminary, not final. Check whether a final result exists that shows an obstructive apnea-hypopnea index of at least 15 events per hour within the past 365 days.
> - C4 (Needs review): The in-person ambulatory evaluations on file are all older than the 180-day lookback window. Check whether a more recent in-person evaluation exists.
> - C5 (Needs review): The birth date is incomplete or not a valid date, so age 18 or older cannot be confirmed. Correct or verify the birth date in the record.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload 78877eed · H10

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C3 needs_review: A sleep study result has no usable date, so it cannot be placed in the 365-day window.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of the six items need attention before submission: two are not met, one needs review, and one needs clinician attestation.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period). Check the coverage record and confirm active coverage before submitting.
> - C2 (Not met): An obstructive sleep apnea diagnosis (G47.33) is on file but is not both active and confirmed. Review the diagnosis record so it shows as active and confirmed.
> - C3 (Needs review): A sleep study result has no usable date, so it cannot be placed in the 365-day window. Find the study date and verify the AHI of at least 15 events per hour.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload 8bbb2e77 · H06

Payload items needing attention:
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Three of the six items need attention before submission: one is not met, one is missing, and one requires clinician attestation.
>
> - C2 (Not met): An obstructive sleep apnea diagnosis is on file, but it is not both active and confirmed. Check the diagnosis entry with the clinical team so the record shows an active, confirmed diagnosis.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record. Locate documentation of a qualifying visit, or flag the gap to the clinical team.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload 9fc5e1e9 · D16

Payload items needing attention:
- C1 missing: No relevant entry was found in the record.
- C2 missing: No relevant entry was found in the record.
- C3 missing: No relevant entry was found in the record.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Five of the six items need attention before submission: four are missing documentation and one needs clinician attestation.
>
> - C1 (Missing): No record of active coverage with Synthetic Health Plan on the as-of date was found. Locate and add evidence of active coverage.
> - C2 (Missing): No record of an active, confirmed obstructive sleep apnea diagnosis (ICD-10-CM G47.33) was found. Add documentation of this diagnosis.
> - C3 (Missing): No diagnostic sleep study was found showing an obstructive apnea-hypopnea index of at least 15 events per hour within the past 365 days. Add the qualifying study report.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record. Add documentation of a qualifying visit.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload a661f75d · D04

Payload items needing attention:
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C3 not_met: The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of the six items still need attention before submission: C2, C3, C4 and C6.
>
> - C2 (Not met): An obstructive sleep apnea diagnosis is on file, but it is not both active and confirmed as the policy requires. Review the diagnosis entry in the record.
> - C3 (Not met): The most recent sleep study in the past 365 days shows a result below the policy threshold of 15 events per hour. Check the study result against the requirement.
> - C4 (Missing): No in-person ambulatory evaluation in the past 180 days was found in the record. Locate and add documentation of one, as the policy requires it.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload b8793f9d · D13, H03

Payload items needing attention:
- C1 missing: No relevant entry was found in the record.
- C2 missing: No relevant entry was found in the record.
- C3 missing: No relevant entry was found in the record.
- C4 missing: No relevant entry was found in the record.
- C5 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> All six items need attention before submission: five have no supporting entry in the record and one requires clinician attestation.
>
> - C1 (Missing): No evidence was found of active coverage with Synthetic Health Plan on the as-of date. Locate and add coverage verification to the record.
> - C2 (Missing): No entry was found for an active, confirmed diagnosis of obstructive sleep apnea (ICD-10-CM G47.33). Obtain documentation of that diagnosis for the record.
> - C3 (Missing): No diagnostic sleep study showing an obstructive apnea-hypopnea index of at least 15 events per hour within the past 365 days was found. Locate and add the study report.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found. Locate and add the visit documentation.
> - C5 (Missing): No record supports that the patient is 18 or older on the as-of date. Add date of birth or age documentation to the record.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload bc5fafe4 · D15

Payload items needing attention:
- C3 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two items need attention before submission: one missing sleep study documentation and one clinician attestation.
>
> - C3 (Missing): No diagnostic sleep study entry was found in the record. Locate and add a study from the past 365 days showing an obstructive apnea-hypopnea index of at least 15 events per hour.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload c4761294 · D11

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 missing: No relevant entry was found in the record.
- C3 needs_review: Sleep study results in the past 365 days disagree: some meet the threshold of 15 events per hour and some do not.
- C4 missing: No relevant entry was found in the record.
- C5 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> All six items need attention before submission: one not met, three missing, one needing review, and one requiring clinician attestation.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but not active on the as-of date (cancelled, draft, or outside the coverage period). Verify the coverage status and period before submitting.
> - C2 (Missing): No entry confirming an active diagnosis of obstructive sleep apnea (ICD-10-CM G47.33) was found in the record. Locate or obtain documentation of this diagnosis.
> - C3 (Needs review): Sleep study results from the past 365 days conflict: some meet the threshold of 15 events per hour and some do not. Review the studies and determine which result applies before submitting.
> - C4 (Missing): No in-person ambulatory evaluation within the past 180 days was found in the record. Locate documentation of a qualifying visit.
> - C5 (Missing): No record entry establishes that the patient is 18 or older on the as-of date. Locate documentation of the patient's age or date of birth.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload c74e6fdd · D12

Payload items needing attention:
- C4 not_met: Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency).
- C5 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Three items (C4, C5 and C6) need attention before this request can be submitted.
>
> - C4 (Not met): The in-person ambulatory evaluation in the past 180 days is not documented. Visits found in that window are not in-person ambulatory visits (for example virtual or emergency), so a qualifying visit must be located or documented.
> - C5 (Missing): No entry was found in the record to show the patient is 18 or older on the as-of date. Locate or add documentation of the patient's age or date of birth.
> - C6 (Attestation required): The record cannot answer this item. The ordering clinician must attest that CPAP instruction was given and that a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload d5266263 · H07

Payload items needing attention:
- C2 needs_review: The diagnosis entry is missing its clinical or verification status.
- C3 needs_review: A sleep study result is recorded in an unexpected unit.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Three items need attention before submission: two need record review and one requires clinician attestation.
>
> - C2 (Needs review): The diagnosis entry for obstructive sleep apnea (G47.33) is missing its clinical or verification status. Check the entry and confirm the diagnosis is recorded as active and confirmed.
> - C3 (Needs review): The sleep study result is recorded in an unexpected unit. Review it to confirm the obstructive apnea-hypopnea index is documented in events per hour and meets the requirement from a study within the past 365 days.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload e4e412a9 · D07

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C3 needs_review: A sleep study result has no usable date, so it cannot be placed in the 365-day window.
- C4 missing: No relevant entry was found in the record.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Five of the six items need attention before submission: two not met, one missing, one needing review, and one requiring clinician attestation.
>
> - C1 (Not met): Synthetic Health Plan coverage is on file but is not active on the as-of date. Check whether it is cancelled, still a draft, or outside the coverage period, and resolve before submitting.
> - C2 (Not met): An obstructive sleep apnea diagnosis is on file but is not both active and confirmed. Confirm the diagnosis status in the record so it shows as active and confirmed.
> - C3 (Needs review): A sleep study result has no usable date, so it cannot be placed within the 365-day window. Review the study and add its date to show whether it qualifies.
> - C4 (Missing): No in-person ambulatory evaluation in the past 180 days was found in the record. Locate and add documentation of a qualifying visit.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload e5f10e35 · D08

Payload items needing attention:
- C1 not_met: Synthetic Health Plan coverage is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period).
- C2 not_met: An obstructive sleep apnea diagnosis is on file but is not both active and confirmed.
- C3 not_met: The most recent sleep study result in the past 365 days is below the policy threshold of 15 events per hour.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four items need attention before submission: three are not met and one requires clinician attestation.
>
> - C1 (Not met): Coverage with Synthetic Health Plan is on file but is not active on the as-of date (cancelled, draft, or outside the coverage period). Check the coverage record and confirm active coverage before submitting.
> - C2 (Not met): An obstructive sleep apnea diagnosis is on file but is not both active and confirmed. Review the diagnosis record so it shows an active, confirmed G47.33 diagnosis.
> - C3 (Not met): The most recent sleep study in the past 365 days shows an apnea-hypopnea index below the policy threshold of 15 events per hour. Review the study result and the policy requirement before submitting.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: PASS

## claude-sonnet-5-5 · payload ec0b5461 · H08

Payload items needing attention:
- C3 needs_review: Relevant entries exist, but all of them are older than the policy's lookback window.
- C4 not_met: Visits in the past 180 days are not in-person ambulatory visits (for example virtual or emergency).
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Four of the six items need attention before submission: C3, C4 and C6 are open, plus C5 is not listed here, so check each action below.
>
> - C3 (Needs review): Sleep study entries exist, but all are older than the policy's 365-day lookback window. Have this reviewed to confirm whether a qualifying diagnostic study within the window is on file.
> - C4 (Not met): Visits in the past 180 days are not in-person ambulatory visits, for example virtual or emergency. Documentation of an in-person ambulatory evaluation in that period is still needed.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: FAIL count wrong: says 4 items; payload has 3 

## claude-sonnet-5-5 · payload eeb1ca3b · D20

Payload items needing attention:
- C5 not_met: The patient is under 18 on the as-of date.
- C6 attestation_required: This cannot be answered from the record; the ordering clinician must attest to it.

Note:

> Two items need attention before submission: one requirement is not met and one needs clinician attestation.
>
> - C5 (Not met): The requirement is that the patient be 18 or older on the as-of date, but the patient is under 18 on that date. Review this item before submitting.
> - C6 (Attestation required): This cannot be answered from the record. The ordering clinician must attest that CPAP instruction was given and a follow-up visit to assess benefit is planned.

Verdict: PASS
