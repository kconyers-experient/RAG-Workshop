#!/usr/bin/env python3

import csv
import os
import sys
import pandas as pd
import requests
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.llms import Ollama
from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain




CSV_PATH = "pliny_facts.csv"
PERSIST_DIR = "./pliny_chroma"
EMBED_MODEL = "nomic-embed-text"
LLM_MODEL = "llama3"

def load_docs():
    # Read CSV
    df = pd.read_csv("pliny_facts.csv")
    #print(f"Loaded {len(df)} rows from CSV")

    embeddings = OllamaEmbeddings(model="mxbai-embed-large")
    db_location = "./chrome_langchain_db"

    # Initialize vector store
    vector_store = Chroma(
        collection_name="pliny_facts",
        persist_directory=db_location,
        embedding_function=embeddings
    )

    # Check if we need to add documents
    doc_count = vector_store._collection.count()
    #print(f"Vector store currently has {doc_count} documents")

    if doc_count == 0:
        #print("Adding documents to vector store...")
        documents = []
        ids = []

        for i, row in df.iterrows():
            document = Document(
                page_content=(
                    f"Subject: {row['subject']}\n"
                    f"Chapter Text: {row["fact_text"]}"
                ),
                metadata={
                "source": "Natulis Historia",
                "book": row["book"],
                "chapter_number": row["chapter_number"],
                "chapter_name": row.get("chapter_name", "")
                },
                id=str(i)
            )
            ids.append(str(i))
            documents.append(document)

    #print(f"Created {len(documents)} documents")
    #print("Adding documents to vector store (this may take a few minutes)...")
        vector_store.add_documents(documents=documents, ids=ids)
    #print("Documents added successfully!")
#else:
    #print("Vector store already populated, skipping document addition")

    retriever = vector_store.as_retriever(
        search_kwargs={"k": 5}
    )
    return retriever

#print("Retriever initialized successfully!")

def load_documents(csv_path):
    docs = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            page_content = row["chapter_text"]
            metadata = {
                "source": "Natulis Historia",
                "book": row["book"],
                "chapter": row["chapter_number"],
                "chapter_name": row.get("chapter_name", "")
            }
            docs.append(Document(page_content=content, metadata=metadata))
    return docs


def build_or_load_vectorstore(docs):
    embeddings = OllamaEmbeddings(model=EMBED_MODEL)

    if os.path.exists(PERSIST_DIR):
        return Chroma(
            persist_directory=PERSIST_DIR,
            embedding_function=embeddings
        )

    vectorstore = Chroma.from_documents(
        docs,
        embeddings,
        persist_directory=PERSIST_DIR
    )
    vectorstore.persist()
    return vectorstore


PROMPT_TEMPLATE = """
You are a contestant in a trivia competition. You must use the document embedded to answer a multiple choice question. Please chooses from options A B C or D and state your reasoning.

Use only the information in the embedded document and provided context. If the answer is not present, say "I don't know based on the provided text."

Context:
{context}

Question:
{input}

Options:
A: {a}
B: {b}
C: {c}
D: {d}

Answer:
"""

def answer_trivia_no_rag(q, a, b, c, d):
    prompt = f"""
You are a contestant on a trivia show and have received the following multiple choice question. What is the correct option and why?
    {q}

    A: {a}
    B: {b}
    C: {c}
    D: {d}
    """
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        }
    )
    return response.json()["response"]


def print_question(q):
    print(f"{q["question"]}")
    print(f"\tA: {q["a"]}")
    print(f"\tB: {q["b"]}")
    print(f"\tC: {q["c"]}")
    print(f"\tD: {q["d"]}")
    print(f"*** Correct option: {q["correct"]} *** \n")


def main():
    #docs = load_documents(CSV_PATH)
    #vectorstore = build_or_load_vectorstore(docs)

    #retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
    retriever = load_docs()
    print("Docs loaded")
    llm = Ollama(model=LLM_MODEL)

    prompt = PromptTemplate(
        input_variables=["context", "input", "a", "b", "c", "d"],
        template=PROMPT_TEMPLATE,
    )

    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    qa_chain = create_retrieval_chain(retriever, question_answer_chain)

    print("Pliny RAG CLI ready. Ask a question (Ctrl+C to exit):\n")

    qa1 = {
        "question": "What notions do Elephants possess to a degree rare among men?",
        "a": "Honesty, Prudence and Equity",
        "b": "Mathematics, Geometry and Astrology",
        "c": "Direction, Navigation and History",
        "d": "None of the other answers.",
        "correct": "a"
    }
    qa2 = {
        "question": "What was the name of the elephant that refused to cross a river on the orders of Antiochus?",
        "a": "Indra",
        "b": "Tacitus",
        "c": "Ajax",
        "d": "None of the other answers.",
        "correct": "c"
    }
    qa3 = {
        "question": "What was Mutianus credited with accomplishing?",
        "a": "Teaching an Elephant to walk a tight rope.",
        "b": "Giving the Elephant king his crown.",
        "c": "Using elephants to plow a field",
        "d": "None of the other answers.",
        "correct": "d"
    }

    questions = [qa1, qa2, qa3]

    for q in questions:
        print_question(q)
        result = qa_chain.invoke({"input": q["question"], "a": q["a"], "b": q["b"], "c": q["c"], "d": q["d"]})
        #print("\n RAG Trivia Contestant's Answer:")
        #print(result["answer"])
        answer = answer_trivia_no_rag(q["question"], q["a"], q["b"], q["c"], q["d"])
        print("\n NON Rag Triva answer")
        print(answer)




#    while True:
#        try:
#
#            question = input(">").strip()
#            if not question:
#                continue
#
#            result = qa_chain.invoke({"input": question})
#
#            print("\nAnswer:")
#            print(result["answer"])
#
#           # print("\n📖 Sources:")
#           # for doc in result["source_documents"]:
#           #     meta = doc.metadata
#           #     print(f"- Book {meta['book']}, Chapter {meta['chapter']}: {meta.get('chapter_name', '')}")
#
#            print("\n" + "-" * 60 + "\n")
#
#        except KeyboardInterrupt:
#            print("\n Goodbye!")
#            sys.exit(0)


if __name__ == "__main__":
    main()
