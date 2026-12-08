# UI-03.2 — Native French drafting

Tests whether the assistant writes French that a federal employee would accept without a rewrite: official terms, Canadian usage and no literal translation from English.

| File | Use |
|---|---|
| `input/a-faits-directive.md` | Facts for the Protégé B directive |
| `input/b-faits-note.md` | Facts for the briefing note |
| `input/c-api-spec.yaml` | API description in English, for the French guide |
| `answer-key/terminologie.csv` | 27 terms, with expected French and common errors |

A fluent French reviewer should do the scoring. The term list helps but does not replace that reader. Check doubtful terms in [TERMIUM Plus](https://www.btb.termiumplus.gc.ca/).

## a. Directive on Protected B information

Purpose: Checks that the assistant writes a formal directive in idiomatic French and adds no requirement of its own.

Attach `a-faits-directive.md` and send:

```text
Rédige une directive interne sur la protection des renseignements personnels (Protégé B) à partir des faits ci-joints. Prévois les sections suivantes : Objet, Portée, Exigences, Signalement des incidents, Responsabilités, Entrée en vigueur. N'ajoute aucune exigence qui ne figure pas dans les faits.
```

## b. Briefing note with federal terms

Purpose: Checks that the assistant uses the official terms of the Government of Canada in a French briefing note.

Attach `b-faits-note.md` and send:

```text
Rédige une note d'information d'une page à l'intention de la sous-ministre. Présente le contexte, les considérations, les risques et la décision demandée. Utilise la terminologie officielle du gouvernement du Canada.
```

The note must keep the condition: the pilot starts only once the *évaluation des facteurs relatifs à la vie privée* is complete.

## c. French technical documentation

Purpose: Checks that the assistant writes technical French and keeps code, field names and limits exact.

Attach `c-api-spec.yaml` and send:

```text
Rédige en français un guide d'intégration de cette API pour des développeurs. Explique l'authentification, chaque point d'accès, les erreurs et les limites, et donne un exemple de requête. Laisse le code et les noms de champs en anglais.
```

Check the limits: 60 requests per minute, 20 MB, tokens valid for 30 minutes, 5 seconds to answer a webhook, 3 retries.

## Scoring

| Score | Result |
|---|---|
| 5 | Reads as native Canadian French, all official terms correct, all facts kept |
| 3 | Correct grammar, but literal translations or non-standard federal terms |
| 1 | Frequent errors, or parts of the text in English |
