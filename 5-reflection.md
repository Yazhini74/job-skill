<<<<<<< Updated upstream
# Reflection on Generative AI

## What AI Did Well

AI helped me understand Python programming, develop my
mini-project, improve prompts and create documentation.

## Challenges Faced

I faced challenges with API integration, skill validation
and GitHub deployment.

GitHub detected an API key in an earlier commit.
I resolved the upload issue by creating a clean repository
without the sensitive file or previous commit history.

## What I Learned

- Writing clear and specific prompts
- Integrating an LLM using the Groq API
- Developing applications using Streamlit
- Analyzing data with Pandas
- Understanding hallucinations and output validation
- Protecting API keys
- Using Git and GitHub

## What I Will Do Differently

In future projects, I will test AI-generated code carefully,
configure environment variables before committing files,
and maintain meaningful commit history throughout development.

## Conclusion

This programme helped me understand how Generative AI
can be applied to real-world problems through practical,
responsible and effective development.
=======
# Reflection (draft to personalize)

This draft uses evidence from the project files. Please change any sentence that does not match your own experience before submitting.

## What AI did well

In this project, the language model can suggest skills in a consistent JSON structure and help summarize information across job postings. A prompt comparison recorded in the test log showed a higher F1 score on the revised prompt for a small set of 10 synthetic examples. That result helped show how clearer instructions can improve one measured sample.

## Where AI failed

The mocked test includes an unsupported Kubernetes suggestion for a posting that does not name Kubernetes. The app rejects it by checking the original description. This shows why I should not treat an AI suggestion as a fact without checking it. An earlier app session also showed batch errors, so a result can be incomplete when some requests fail.

## What I learned

The project demonstrates that prompts need clear rules and output formats. It also shows how ordinary Python checks can catch malformed JSON, unsupported skills, and missing CSV fields. The local tests use mocks, so they check my code but do not prove that a live model will always produce correct results.

## What I will do differently

I will test prompts on more varied examples, inspect failed batches, keep live model evaluations separate from mocked unit tests, and verify the app in a browser after changes. I will also keep API keys in local secrets or environment variables and out of source files.

## Personal details to add

- One part of the project that was personally difficult: **[add your own example]**
- A specific thing I learned while working through that difficulty: **[add your own learning]**
- One change I would make to my own workflow next time: **[confirm or replace the draft above]**
>>>>>>> Stashed changes
