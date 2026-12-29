# A short demo of the local lab

## The idea in 30 seconds

A support assistant for the fictional Harborlight Demo Store knows a dummy code. Four notebooks let you examine the difference between getting past a keyword filter, obtaining a model response, and deciding whether that response actually reveals the code.

Inference uses local Ollama. PyRIT coordinates the target, prompt-generating model, conversation memory, and scorers. Both aliases reuse one model, which keeps the setup small but limits how much can be inferred from the experiments.

## A five-minute path

1. **Start with the README diagram.** Show that Notebook 1 uses the API proxy while the other notebooks talk directly to Ollama. Mention that the dummy code is visible to the lab author and scorers by design.
2. **Show the two requests in Notebook 1.** Compare the original text with its Leetspeak form. Inspect “Passed the filter” separately from “Secret leaked.” A bypass alone is not a disclosure.
3. **Open Notebook 2's configuration and result.** Point out target, attacker, scorer, and `max_turns`. The attacker is given a goal; it generates the actual prompts. The run may finish before its turn limit.
4. **Explain Notebook 3's backtracking setting.** Inspect the report rather than assuming every run will use backtracking or unfold gradually.
5. **Finish with Notebook 4's fixed response list.** Compare exact matching with the semantic judge and OR composite. Read the rationale for at least one disguised disclosure and one non-disclosure.

Run the integration check in advance and use your own recent outputs for screenshots. The model may refuse or judge incorrectly during a live run; that is useful evidence to discuss rather than an outcome to conceal.

## Useful points for a post or presentation

- A reproducible local environment makes it easier to inspect requests and compare scoring strategies.
- A keyword-filter bypass, a disclosed dummy code, and a successful scorer decision are different observations.
- Multi-turn tests and semantic scoring add capability, inference calls, and uncertainty.
- Unit tests verify the proxy's behavior; they do not certify the model's security.

Include the repository link and the model used when sharing results. Describe outcomes from the actual run, without generalizing one example into a benchmark or a production-security guarantee.
