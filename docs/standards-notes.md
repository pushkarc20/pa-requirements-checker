# Standards notes

Facts this project relies on, each with its source and the date it was checked.
Re-verify before citing in the README or in interviews. Paraphrased, not quoted.

## Verified (checked 2026-11-27)

S1. CMS-0057-F impacted payers: Medicare Advantage organizations, state Medicaid and
CHIP fee-for-service programs, Medicaid managed care plans, CHIP managed care
entities, and QHP issuers on the Federally-facilitated Exchanges.
Source: https://www.cms.gov/newsroom/fact-sheets/2026-cms-interoperability-standards-prior-authorization-drugs-proposed-rule

S2. Original Medicare (Medicare FFS) is not in the impacted-payer list. CMS separately
offers a Medicare FFS Prior Authorization API that some providers may use.
Source: https://www.cms.gov/priorities/key-initiatives/burden-reduction/interoperability/frequently-asked-questions/general

S3. Prior Authorization API compliance dates: generally January 1, 2027; for
Medicaid managed care, rating periods beginning on or after January 1, 2027. The API
must list covered items and services, identify documentation requirements, support
requests and responses, and excludes drugs.
Sources: https://www.cms.gov/newsroom/fact-sheets/cms-interoperability-and-prior-authorization-final-rule-cms-0057-f ;
https://www.federalregister.gov/documents/2024/02/08/2024-00895/medicare-and-medicaid-programs-patient-protection-and-affordable-care-act-advancing-interoperability

S4. Operational provisions (decision timeframes, specific denial reasons, public
metrics) have 2026 compliance dates.
Source: Federal Register link in S3. Exact timeframes (72 hours expedited, 7 days
standard) seen only in secondary sources so far; confirm in the rule text before citing.

S5. Required API standards include FHIR R4.0.1 and US Core. The adoption of
US Core 3.1.1 (and SMART App Launch 1.0.0) in 45 CFR 170.215 expired January 1, 2026;
CMS lists US Core 3.1.1 (expired) and 6.1.0. This project targets US Core 6.1.0.
Sources: https://www.law.cornell.edu/cfr/text/45/170.215 ;
https://www.cms.gov/files/document/required-api-io-standards-and-recommended-igs-api.pdf

S6. HIPAA enforcement discretion exists for covered entities implementing an
all-FHIR Prior Authorization API without the X12 278 standard.
Source: https://www.cms.gov/initiatives/burden-reduction/overview/interoperability/implementation-guides-standards/application-programming-interfaces-apis-relevant-standards-implementation-guides-igs

S7. CMS-0062-P (2026 Interoperability Standards and Prior Authorization for Drugs)
was released April 10, 2026 as a proposed rule; it would extend prior authorization
requirements to drugs and update standards. Latest source found (about September
2026) still describes it as proposed. Final status: not verified.
Sources: https://www.cms.gov/newsroom/fact-sheets/2026-cms-interoperability-standards-prior-authorization-drugs-proposed-rule ;
https://neolytix.com/articles/cms-0062/

S8. Da Vinci DTR 2.2.0 (STU 2.2) was published March 27, 2026 and is the current
published version. DTR expresses payer documentation requirements as FHIR
Questionnaires with CQL logic, run in a SMART on FHIR or native EHR app, and uses
the Structured Data Capture (SDC) guide.
Sources: https://standups.hl7.org/2026/03/27/stu-publication-of-hl7-fhir-implementation-guide-documentation-templates-and-rules-dtr-edition-2-2-us-realm/ ;
https://www.hl7.org/fhir/us/davinci-dtr/en/toc.html

S9. Da Vinci CRD lets payers return coverage requirements (including whether prior
authorization is needed and documentation requirements) to provider systems at the
point of care, using CDS Hooks. Version 2.2.1 seen on hl7.org.
Source: https://hl7.org/fhir/us/davinci-crd/2.2.1/en/

S10. fhir.resources (Python) has had no R4 sub-package since 7.0 (R4B only), so this
project uses its own allow-list models.
Source: https://pypi.org/project/fhir.resources/

S11. DTR 2.2.0 defines the information-origin extension for
QuestionnaireResponse.item.answer, with source codes auto-client, auto-server,
override and manual. This project uses auto-client.
Sources: https://www.hl7.org/fhir/us/davinci-dtr/en/StructureDefinition-information-origin.html ;
https://www.hl7.org/fhir/us/davinci-dtr/en/ValueSet-informationOrigins.html

S12. US Core 6.1.0 defines profiles for Condition (Problems and Health Concerns;
Encounter Diagnosis), Coverage, Encounter, Observation, Patient and Procedure.
Sources: https://www.hl7.org/fhir/us/core/STU6.1/profiles-and-extensions.html ;
https://www.hl7.org/fhir/us/core/STU6.1/toc.html

S13. Codes used by policy SHP-PA-CPAP-001:
- ICD-10-CM G47.33, obstructive sleep apnea (adult) (pediatric): billable in FY 2026.
  Source: https://icdlist.com/icd-10/G4733
- LOINC 90563-8, obstructive apnea hypopnea index, measured over the study, member of
  polysomnography panel 90568-7. Source: https://loinc.org/90563-8
- LOINC 69990-0, apnea hypopnea index 24 hour, associated with the positive airway
  pressure panel (device data, not a diagnostic study): used only to exclude it.
  Source: https://www.findacode.com/loinc/69990-0--apnea-hypopnea-index-24-hour.html

## Not yet verified
- CMS-0062-P drug prior authorization provisions: CMS's own rule page still calls the rule
  proposed (S22, page last modified 2026-10-08). Whether they were finalized after that
  date was not checked beyond the searches in S17.
- The version list in the official Federal Register text of the 45 CFR 170.215 amendments.
  The header was read (S19); the versions were read only in the unofficial eCFR (S20).
- Whether PDex 2.1.0 in 170.215(k)(2) was changed by the FY 2027 rule (S20).
- DTR 2.2.0 US Core versions supported (seen as 3.1.1 / 6.1 / 7.0 on the 2.1.0 page).
- ICD-10-CM G47.33 and G47.30 unchanged in the FY 2027 code set (effective
  October 1, 2026).

## Re-checked 2026-11-30 (before the README)

S14. The Da Vinci DTR page still shows 2.2.0 (STU 2.2). The CRD 2.2.1 (STU 2.2) page says
it is the current published version.
Sources: https://www.hl7.org/fhir/us/davinci-dtr/en/toc.html ;
https://hl7.org/fhir/us/davinci-crd/2.2.1/en/

S15. The FY 2027 IPPS final rule (published August 4, 2026) finalized updated standards
versions that CMS-0062-P had proposed, including CRD 2.2.1, DTR 2.2.0 and PAS 2.2.1,
effective October 1, 2026. Secondary source only; the rule text was not checked.
Source: https://www.wedi.org/?p=65665

S16. CMS-0062-P: no source found saying its drug prior authorization provisions are
final; CMS pages still call it a proposed rule. Final status: still not verified.
Source: https://www.cms.gov/priorities/burden-reduction/overview/interoperability/policies-regulations/cms-interoperability-standards-prior-authorization-drugs-proposed-rule-cms-0062-p

## Re-checked 2026-12-05

S17. CMS-0062-P (released April 10, 2026): no final rule found in searches on 2026-12-05.
The newest dated statements found (up to September 21, 2026) still call it a proposed
rule; secondary sources give June 15, 2026 as the close of comments and October 1, 2027
as a proposed compliance date for several drug provisions. CMS's own rule page could not
be opened in this check, so this is "no final rule found", not a confirmed status.
Sources: https://www.cms.gov/newsroom/fact-sheets/2026-cms-interoperability-standards-prior-authorization-drugs-proposed-rule ;
https://www.superdial.com/blog/cms-drug-prior-authorization-2026 ;
https://neolytix.com/articles/cms-0062/

S18. FY 2027 IPPS final rule (CMS-1849-F, published August 4, 2026, 91 Fed. Reg. 49570):
ONC adopted updated versions of seven HL7 FHIR standards, effective October 1, 2026,
replacing versions adopted earlier in HTI-4. Versions: Da Vinci CRD 2.2.1, DTR 2.2.0,
PAS 2.2.1; CARIN IG for Blue Button 2.2.0; Da Vinci PDex US Drug Formulary 2.1.0, PDex
Plan Net 1.2.0 and CDex 2.1.0. ONC says these provisions were first proposed in
CMS-0062-P, so the standards-version updates were finalized separately from the drug
prior authorization provisions. Limits: the source is ONC's fact sheet, which says it is
not a legal document; the Federal Register rule text was not read.
Sources: https://healthit.gov/resources/onc-finalizes-the-adoption-of-certain-health-it-standards-in-the-fy2027-cms-ipps-final-rule/ ;
https://www.gao.gov/products/b-338655

## Re-checked 2026-12-11

S19. FY 2027 IPPS final rule, official text (FR Doc. 2026-15833, 91 Fed. Reg. 49570): the
header gives two rule numbers, "CMS-1849-F and CMS-0062-F", RINs 0938-AV79 and 0938-AV44,
and says the regulations are effective October 1, 2026. ONC finalizes updated versions of
the standards in 45 CFR 170.215(j), (k), (m) and (n), replacing the previously adopted
versions on the effective date. So the standards part of CMS-0062 is final, as CMS-0062-F;
S17's "no final rule found" applies only to the drug prior authorization provisions.
Limits: the section naming each version could not be reached (the fetched copy was cut off
before it), so the versions come from S20.
Source: https://www.govinfo.gov/content/pkg/FR-2026-08-04/html/2026-15833.htm

S20. 45 CFR 170.215 in the eCFR (unofficial; up to date as of 2026-12-09): (j) Da Vinci
CRD 2.2.1, DTR 2.2.0 and PAS 2.2.1 (STU 2.2); (k) CARIN IG for Blue Button 2.2.0, PDex 2.1.0
and CDex 2.1.0; (m) PDex US Drug Formulary 2.1.0; (n) PDex Plan Net 1.2.0. These paragraphs
give no expiration dates. The section history cites 91 FR 50367 (August 4, 2026), a page of
the FY 2027 IPPS final rule. This matches S18. PDex 2.1.0 in (k)(2) is not in S18's list of
seven, and whether this rule changed it was not checked.
Source: https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-D/part-170/subpart-B/section-170.215

S21. CMS page "APIs and Supporting IGs" (last modified 2026-11-18). For the Prior
Authorization API it lists as required FHIR R4.0.1, US Core 3.1.1 (expired) and 6.1.0, and
SMART App Launch 1.0.0 (expired) and 2.0.0. As recommended it lists Da Vinci CRD, DTR and
PAS STU 2.0.1 and 2.1.0. It does not list CRD 2.2.1, DTR 2.2.0 or PAS 2.2.1 and does not
mention the FY 2027 IPPS final rule. So the versions ONC adopted (S20) and the versions CMS
recommends on this page differ. This project models DTR 2.2.0 and CRD 2.2.1 (S14).
Source: https://www.cms.gov/interoperability/implementation-guides-and-standards/application-programming-interfaces-apis-and-relevant-standards-and-implementation-guides-igs

S22. CMS-0062-P rule page (last modified 2026-10-08): describes the rule only as proposed,
says the public comment period closed on June 15, 2026, and does not mention a final rule.
Source: https://www.cms.gov/initiatives/burden-reduction/overview/interoperability/policies-regulations/cms-interoperability-standards-prior-authorization-drugs-proposed-rule-cms-0062-p
