# Training Design
## Goals
1.  Demonstrate what RAG is and why it is useful
    -   RAG is useful as it allows LLMs to have access to domain specific datasets that can increase its effectiveness for a given task or environment.
2.  Teach people how to build a simple RAG assisted agent with a bedrock LLM and langchain
## Approach
To do this, I decided on the format of a trivia contest, to be answered by the langchain assisted LLM. However, normal trivia is likely to be in the training set of most models, so I opted for a specialized set of questions. In this case, I chose to base my questions of off the 1855 translations of Pliny the Elder's *Naturalis Historia*. In addition to being public domain and easily accessible on Project Gutenberg, this specific choice provides me with two layers of obfuscation:

1.  Many of the facts in the *Naturalis Historia* are bad data in terms of normal LLM usage. If ChatGPT told you that the Scorpions of certain regions only harm the natives of that region, it would be considered a hallucination. But in the context of the *Naturalis Historia* this is a completely valid and true fact.
2.  This particular translation is quite old, and has many names of people and places spelled quite differently than how we would commonly render them today. This provides a further distance between possible questions and answers, as LLMS will likely be unable to link the correct persons and places with the more recent writings on these subject<sup><a id="fnr.1" class="footref" href="#fn.1" role="doc-backlink">1</a></sup>s.

## Benchmarks:

In order to make sure this approach would have the desired affect, I wanted to benchmark my Pliny's trivia on existing AI models. To do so, I used the following prompt and questions. The correct answer for each question is marked with <-. See Addition Information on how I came of with these questions.

-   **Prompt:** You are a contestant on a trivia show and have received the following multiple choice question. What is the correct option and why?
-   **Q1:** What notions do Elephants possess to a degree rare among men?
        A: Honesty, Prudence and Equity <-
        B: Mathematics, Geometry and Astrology
        C: Direction, Navigation and History
        D: None of the other answers.
-   **Q2:** What was the name of the elephant that refused to cross a river on the orders of Antiochus?
        A: Indra
        B: Tacitus
        C: Ajax <-
        D: None of the other answers.
-   **Q3:**What was Mutianus credited with accomplishing?
        A: Teaching an Elephant to walk a tight rope.
        B: Giving the Elephant king his crown.
        C: Using elephants to plow a field
        D: None of the other answers. <- (Mutianus is credited with teaching an Elephant to write Greek letters)

### ChatGPT

1/3 correct.
Correctly got Honesty Prudence and Equity, but actually over corrected on Ajax, preferring the latinized Aiax and selecting "None." It also completely failed to pick up on Mutianus's teaching elephants Greek and selected "plowing fields."

### Claude

2/3 correct\*
Claude was able to get questions 1 and 2 correct, however it did so by citing some Renaissance era papers by Michel de Montaigne. It also failed to cite the Greek letters incident correctly, though it selected tight rope walking instead.


### Local LLama3 no RAG

2/3 correct\*
The first question was answered correctly, but quoted the wrote source (in this case Aristotle's *Historia Animalium*). The second question it missed completely, and the third it got correct, but again for the wrong reasons. It conflated Mutianus with Marcus Valerius Martialis, a different historical figure.


### eGPT
-   Not yet tested

### Local LLama3  + RAG
3/3 correct
All were correct.

### Conclusion
With this small of a sample, it is difficult to be fully conclusive, however I believe the general trend shows that the RAG section does help tailor the responses in a meaningful way.

## Workshop Design

We will give participants access to a large version of pliny_facts.csv as the RAG document. They will be tasked with answering 10 trivia questions related to its content, using python, bedrock models and langchain to develop an RAG assisted agent to answer the questions.

### Pre-workshop requirements - presenters

1.  TODO: requirements.txt for all required libraries - me

2.  TODO: github repo for participants to pull the skeleton code from - me

3.  TODO: bedrock set up - TJ

4.  TODO: full pliny<sub>facts.csv</sub> - me

5.  TODO: 10 questions for the LLMs to answer (in plain text and JSON format) - me

6.  TODO: Slide Deck for review - TJ and me

    1.  TODO: Explaination of RAG
    
    2.  TODO: Explaination of Langchain
    
    3.  TODO: Explaination of Bedrock and access
    
    4.  TODO: Challenge Description
    
    5.  TODO: Benchmarks (against ten question quiz with final pliny_facts.csv)
    
    6.  TODO: Resources Slide (should have github repo, code snippets for bedrock connection and langchain from my PoC bot)


### Pre-Workship nice to haves - presenters:

1.  TODO: Automatic Grading system for the quiz - me


### Goals

1.  Bare Minimum Effort
    Participants create a agent with which has access to pliny_facts.csv
2.  Average Effort
    Participants create a agent which they can manually ask a question and then deliver a repose to the trivia question manually based on the answer.
3.  High Effort
    Participants create a agent which can ingest the JSON formatted questions and return an answer key.



# Additional Information:
## Question Generation

I generated the questions as follows:

1.  I took one of the books of the target text, in this case book 8
2.  I wrote a python script with split the book into chapters, which just the fields Name, Number and Text (ancient chapters are more like long paragraphs)
3.  I passed each chapter to an LLM prompt to extract 5 facts and store each fact in a document alongside it's book and chapter (pliny<sub>facts.csv</sub>)
4.  For each fact, I used another LLM prompt to generate a trivia question and correct answer
    1.  most of these were complete garbage, but I was going to volume
5.  I culled out three good questions and created the multiple choice options manually. I chose these specifically to give the LLMS a hard time and confuse them.


# Footnotes

<sup><a id="fn.1" href="#fnr.1">1</a></sup> For example, "Mutianus" is more commonly rendered "Mucianus" and refers to Gaius Licinius Mucianus, a Roman general of the first century.
