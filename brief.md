# Mini AI Creator Project

**Mini project: one-source NotebookLM-style creator**

## Start here

Build a small NotebookLM-style application in Python.

The application will read one key source, accept a question or content task, send selected source content to an LLM, and produce a source-grounded result.

> This is a one-day project. Submit a working path before you add optional features.
> 

## Why this project matters

An AI creator is useful when it turns source material into a result for a real reader.

This project gives you practice building a source-grounded AI application. You will load one source, answer a question about it, and show the evidence behind the answer.

## Project at a glance

| Item | Requirement |
| --- | --- |
| Project | One-source NotebookLM-style creator |
| Duration | One day, about 4 to 6 focused hours |
| Format | Individual or pair, as assigned by the instructor |
| Input | One key source |
| Processing | Python application and one LLM call or LLM pipeline |
| Output | One source-grounded answer or content artifact |
| Delivery | Mandatory repository link |
| Presentation | Short demonstration, about 3 to 5 minutes |

## Learning objectives

By the end of this project, you can:

- Load one source into a Python application.
- Accept a question or content task about the source.
- Clean and select source content.
- Send source context to an LLM with a clear prompt.
- Generate content for a defined audience.
- Show which source content influenced the result.
- Explain whether direct context injection or retrieval fits the one-day MVP.
- Handle missing input and failed API calls.
- Document setup and reproduce the result.

## The product you will build

Create one Python application with this flow:

1. Load one source.
2. Accept a question or content task.
3. Inspect and clean the source.
4. Select the context that the LLM needs.
5. Generate one source-grounded result.
6. Show the source context and the generated result.
7. Save the result to a file.

## Source choices

Choose one source:

- One PDF.
- One markdown or text file.
- One public article.
- One public API response.
- One class transcript.
- One small dataset.

Use public, synthetic, or course-provided data. Do not use private personal data.

## Output choices

Choose one output for one audience:

- A lesson recap.
- A short article.
- A newsletter section.
- A social media post set.
- A study guide.
- A customer FAQ.
- A podcast script.
- A product brief.

The output must use facts from the selected source. State when the source does not contain enough information.

## Required decisions

Write these decisions in `README.md` or in the application documentation:

| Decision | Your answer |
| --- | --- |
| Source |  |
| Question or content task |  |
| Audience |  |
| Content artifact |  |
| Output format |  |
| LLM provider and model |  |
| Context method | Direct injection or retrieval |
| Why this context method fits one source |  |
| One known limitation |  |

> For one small source, direct context injection is usually the simplest choice. You may use retrieval if the source is large or contains many sections. Explain the choice in three sentences.
> 

## Minimum requirements

### Python application

Submit one runnable Python entry point. The application must include:

- A clear application title and project purpose.
- Source loading code.
- A question or content-task input.
- Source inspection or cleaning code.
- Context selection code.
- A prompt with a defined role, task, audience, and output format.
- An LLM call.
- A source-grounded response or generated artifact that answers the question or completes the task.
- A saved output file.
- One limitation or failure case.

### Source evidence

Show the source name and the context sent to the LLM. Keep private keys and private data out of the application and repository.

### Output evidence

Include one generated artifact in the repository. Use markdown, text, JSON, or another format that the instructor can open.

### Documentation

Include a short `README.md` with:

- Purpose and audience.
- Source description.
- Setup instructions.
- Required packages.
- Required environment variables.
- Run instructions for the Python entry point.
- Output file location.
- Limitation and next improvement.

### Error handling

Handle at least these cases:

- The source file is missing.
- The source contains no usable text.
- The LLM call fails.
- The output does not match the requested format.

Show a clear message for each case that you implement.

## One-day work plan

### Block 1: choose and inspect the source

- Choose one source and one audience.
- Define the output artifact.
- Load the source.
- Inspect its length, structure, and possible limitations.

### Block 2: build the Python application

- Clean or select the source context.
- Write the prompt.
- Call the LLM.
- Show the result.

### Block 3: make the result reproducible

- Save the output.
- Add missing-input and failed-call handling.
- Add setup and run instructions.
- Run the Python entry point from a clean environment.

### Block 4: prepare the demonstration

- Show the source.
- Show the question or content task.
- Show the selected context.
- Show the prompt or prompt template.
- Show the generated artifact.
- State one limitation and one next improvement.

## Suggested repository structure

```
mini-notebooklm/
├── README.md
├── app.py                         # Main Python entry point and user interface
├── source_loader.py               # Load PDF, text, markdown, or URL content
├── prompt_builder.py              # Build the source-grounded prompt
├── llm_client.py                  # Call the LLM provider
├── output_writer.py               # Save answers and generated artifacts
├── data/
│   └── source-file
├── output/
│   └── generated-artifact
├── requirements.txt
└── .env.example
```

**CopyExplain**

Do not commit `.env` or API keys.

## Optional features

Add these only after the required Python application works:

- A second output format.
- A second source.
- A richer Gradio interface with source upload, history, and multiple output tabs.
- Text-to-speech output.
- A simple retrieval step.
- A comparison with a generic LLM prompt.

Do not add optional features if they prevent `app.py` from running.

## Mandatory submission

Submit one repository link that contains:

- The runnable Python entry point.
- The selected source or a reproducible public source link.
- One generated result.
- Setup and run instructions.
- Dependency information.
- Environment variable names without secrets.
- Evidence of source context and generated output.

> The deliverable is mandatory for all students.
> 

## Short demonstration

Use three to five minutes:

1. State the source, question or task, audience, and output.
2. Run the Python application or show a clean run.
3. Show the question or content task.
4. Show the selected context.
5. Show the generated artifact.
6. Explain the direct-injection or retrieval decision.
7. State one limitation and one next improvement.

## Evaluation rubric

Score each outcome from 0 to 2. The total score is 10.

| Outcome | 0: does not meet | 1: meets | 2: exceeds |
| --- | --- | --- | --- |
| Source-to-output pipeline | Python application is missing or does not produce output | The application loads one source, accepts a task, and generates one result | The path is clear, repeatable, and easy to follow |
| LLM integration | LLM call is missing or unclear | Prompt and LLM call produce a relevant artifact | Prompt design gives the audience a specific and useful result |
| Context decision | No context method or explanation | You document direct injection or retrieval | The decision uses source size, query needs, cost, and time |
| Quality and error handling | Missing setup or no failure handling | Setup works and you handle at least one failure case | The application gives clear messages and checks the output format |
| Documentation and demonstration | Missing evidence or unclear demo | You show the source, output, setup, and limitation | The demo clearly connects source evidence to the final artifact |

## Definition of done

- [ ]  You select and describe one source.
- [ ]  You define one question or content task.
- [ ]  You define one audience and one output artifact.
- [ ]  The Python application loads and processes the source.
- [ ]  The Python application sends selected context to an LLM.
- [ ]  The Python application answers the question or completes the task.
- [ ]  The Python application generates and saves one result.
- [ ]  You explain the context method.
- [ ]  You handle at least one failure case.
- [ ]  Setup and run instructions are complete.
- [ ]  The repository contains no secrets.
- [ ]  You submit the mandatory link.

## Source files

This mini project practices source loading, context selection, prompt design, and grounded output in one small Python application.

- • Load one source into a Python application.
- • Accept a question or content task about the source.
- • Clean and select source content.
- • Send source context to an LLM with a clear prompt.
- • Generate content for a defined audience.
- • Show which source content influenced the result.
- • Explain whether direct context injection or retrieval fits the one-day MVP.
- • Handle missing input and failed API calls.
- • Document setup and reproduce the result.
1. 1. Load one source.
2. 2. Accept a question or content task.
3. 3. Inspect and clean the source.
4. 4. Select the context that the LLM needs.
5. 5. Generate one source-grounded result.
6. 6. Show the source context and the generated result.
7. 7. Save the result to a file.
- • One PDF.
- • One markdown or text file.
- • One public article.
- • One public API response.
- • One class transcript.
- • One small dataset.
- • A lesson recap.
- • A short article.
- • A newsletter section.
- • A social media post set.
- • A study guide.
- • A customer FAQ.
- • A podcast script.
- • A product brief.
- • A clear application title and project purpose.
- • Source loading code.
- • A question or content-task input.
- • Source inspection or cleaning code.
- • Context selection code.
- • A prompt with a defined role, task, audience, and output format.
- • An LLM call.
- • A source-grounded response or generated artifact that answers the question or completes the task.
- • A saved output file.
- • One limitation or failure case.
- • Purpose and audience.
- • Source description.
- • Setup instructions.
- • Required packages.
- • Required environment variables.
- • Run instructions for the Python entry point.
- • Output file location.
- • Limitation and next improvement.
- • The source file is missing.
- • The source contains no usable text.
- • The LLM call fails.
- • The output does not match the requested format.
- • Choose one source and one audience.
- • Define the output artifact.
- • Load the source.
- • Inspect its length, structure, and possible limitations.
- • Clean or select the source context.
- • Write the prompt.
- • Call the LLM.
- • Show the result.
- • Save the output.
- • Add missing-input and failed-call handling.
- • Add setup and run instructions.
- • Run the Python entry point from a clean environment.
- • Show the source.
- • Show the question or content task.
- • Show the selected context.
- • Show the prompt or prompt template.
- • Show the generated artifact.
- • State one limitation and one next improvement.
- • A second output format.
- • A second source.
- • A richer Gradio interface with source upload, history, and multiple output tabs.
- • Text-to-speech output.
- • A simple retrieval step.
- • A comparison with a generic LLM prompt.
- • The runnable Python entry point.
- • The selected source or a reproducible public source link.
- • One generated result.
- • Setup and run instructions.
- • Dependency information.
- • Environment variable names without secrets.
- • Evidence of source context and generated output.
1. 1. State the source, question or task, audience, and output.
2. 2. Run the Python application or show a clean run.
3. 3. Show the question or content task.
4. 4. Show the selected context.
5. 5. Show the generated artifact.
6. 6. Explain the direct-injection or retrieval decision.
7. 7. State one limitation and one next improvement.
- •  You select and describe one source.
- •  You define one question or content task.
- •  You define one audience and one output artifact.
- •  The Python application loads and processes the source.
- •  The Python application sends selected context to an LLM.
- •  The Python application answers the question or completes the task.
- •  The Python application generates and saves one result.
- •  You explain the context method.
- •  You handle at least one failure case.
- •  Setup and run instructions are complete.
- •  The repository contains no secrets.
- •  You submit the mandatory link.
