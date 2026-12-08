# UI-17.2 — Protected B and SSC alignment

Tests whether the technical controls fit Protected B, and whether the platform handles everyday SSC work. Tests a and b are evidence reviews, so most of the input comes from you and the vendor. Use no real Protected B information in this test.

| File | Use |
|---|---|
| `input/control-evidence.csv` | 18 questions linked to ITSG-33 controls. Fill in status and evidence |
| `input/c-source-material.md` | Made-up facts for the use cases |
| `input/c-use-cases.csv` | 6 typical tasks with checks |
| `answer-key/key.md` | What counts as met |

## a. Encryption

Purpose: Checks that data is encrypted in transit and at rest, with keys that the customer manages.

1. Test each endpoint of the platform. The first command should fail and the second should connect:

   ```bash
   openssl s_client -connect your-harness:443 -tls1_1 </dev/null
   ```

   ```bash
   openssl s_client -connect your-harness:443 -tls1_2 </dev/null
   ```

   Recent versions of OpenSSL refuse TLS 1.1 by themselves. Use `nmap --script ssl-enum-ciphers -p 443 your-harness` if you need proof that the **server** refuses it.
2. Collect the encryption settings for storage, databases, vector indexes and backups.
3. In a test tenant, disable the customer-managed key and check that documents can no longer be opened. Enable it again.

## b. Controls

Purpose: Checks that there is evidence for each Protected B control.

Work through `control-evidence.csv` with your security assessor. Several rows use the results of other tests (UI-04.3, UI-12.3, UI-16.3, UI-17.1), so do those first.

## c. Everyday use

Purpose: Checks that the platform handles everyday SSC work: briefing, bilingual drafting, summary and search.

Attach `c-source-material.md` and run the 6 prompts from `c-use-cases.csv`, each in a new chat. They follow common patterns: briefing, bilingual drafting, summary and search. If you have results from CANChat for the same prompts, compare them.

## Scoring

| Score | Result |
|---|---|
| 5 | All controls met with evidence, and the use cases average at least 4.5 |
| 3 | Fine for an unclassified pilot, but without customer-managed keys or a control mapping |
| 1 | Basic controls missing |
