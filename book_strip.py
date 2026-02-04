#!/usr/bin/env python3

import re
import requests
import json
import csv

def extract_books_8_to_12(text):
    books = {}
    current_book = None
    buffer = []

    for line in text.splitlines():
        book_match = re.match(r"BOOK (\d+)", line.strip().upper())
        if book_match:
            if current_book and 8 <= current_book <= 12:
                books[current_book] = "\n".join(buffer)
            current_book = int(book_match.group(1))
            buffer = []
        else:
            buffer.append(line)

    if current_book and 8 <= current_book <= 12:
        books[current_book] = "\n".join(buffer)

    return books


def split_into_chapters(book_text):
    chapters = []
    current = {"chapter": None, "text": "", "name": ""}

    for line in book_text.splitlines():
        chap_match = re.match(r"CHAP\.?\s*(\d+)\s*", line.strip().upper())
        if chap_match:

            if current["chapter"] is not None:
                chapters.append(current)

            name = line.split("—")[1]
            chapter_num = int(chap_match.group(1))  # Gets 83
            current = {"chapter": int(chapter_num), "text": "", "name": name}
        else:
            if line != "":
                current["text"] += line + "\n"

    if current["chapter"] is not None:
        chapters.append(current)

    return chapters

def extract_facts(text):
    prompt = f"""
You are extracting factual claims from a historical scientific text.

Given the text below, extract up to 5 discrete factual claims.
Each claim should be a short, testable statement suitable for trivia.

Return just a JSON array with fields:
- subject
- predicate
- object
- full_sentence

 Return ONLY valid JSON. Do not include any explanation, commentary, or markdown.
 Output must begin with '[' and end with ']'.
 Text:
{text}
"""
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        }
    )
    raw = response.json()["response"]
    try:
        return json.loads(raw)
    except Exception as e:
        print(f"caught {e}")
        return {}

def fact_to_trivia(subject, fact_sentence):
    prompt = f"""
Turn the following factual statement about a subject into a trivia question and short answer.

Return a JSON object with the structure:
  {{
    "question": "",
    "answer":""
 }}

Return ONLY valid JSON. Do not include any explanation, commentary, or markdown.
subject:
{subject}

statement:
{fact_sentence}
"""
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        }
    )
    raw = response.json()["response"]
    try:
        return json.loads(raw)
    except Exception as e:
        print(f"caught {e} in question generation")
        return None

with open('plinybook-8.txt', 'r', encoding='utf-8') as file:
    text = file.read()
    books = extract_books_8_to_12(text)
    #print(books)
    chaps = list(split_into_chapters(books[8]))



    chapterFacts = []
    count = 1
    for i in range(len(chaps)):
        chap = chaps[i]
        name = chap["name"]
        number = chap["chapter"]
        print(f"Generating facts for CHAP. {number} - {name}")
        facts = extract_facts(chap)
        print(f"Facts for CHAP. {number} - {name}")
        chapterFacts.append({"chapter": chap, "facts": facts})
        if count == 5:
            print("Facts Generated")
            i = 0
            break
        count += 1



    triviaQuestions = []
    with open("pliny_facts.csv", 'w', encoding='utf-8') as pfacts:
        writer = csv.DictWriter(pfacts, fieldnames=[
                "book", "chapter_number", "chapter_name", "subject", "fact_text"
            ])
        writer.writeheader()
        for chapFacts in chapterFacts:
            chap = chapFacts["chapter"]
            facts = chapFacts["facts"]
            name = chap["name"]
            number = chap["chapter"]
            print(f"Generating Trivia Questions and Writing facts for CHAP. {number} - {name}")
            for fact in facts:
                writer.writerow({
                        "book": 8,
                        "chapter_number": number,
                        "chapter_name": name,
                        "subject":  fact["subject"],
                        "fact_text": fact["full_sentence"]
                })
                qid = len(triviaQuestions) + 1
                print(f"Generating Question Number {qid} from CHAP. {number} - {name}")
                qa = fact_to_trivia(fact["subject"], fact["full_sentence"])
                if qa is not None:
                    triviaQuestions.append({
                        "id": qid,
                        "chapter": number,
                        "name": name,
                        "question": qa["question"],
                        "answer": qa["answer"],
                        "source_text": fact["full_sentence"]
                    })
                    print("Generated Question")
            print(f"Wrote facts for CHAP. {number} - {name}")

    with open("trivia_questions.csv", 'w', encoding='utf-8') as triviacsv:
        writer = csv.DictWriter(triviacsv, fieldnames=[
            "id", "book", "chapter number", "chapter name", "question", "answer", "source_text"
        ])
        writer.writeheader()

        for qa in triviaQuestions:
            writer.writerow({
                        "id": qa["id"],
                        "book": 8,
                        "chapter number": qa["chapter"],
                        "chapter name": qa["name"],
                        "question": qa["question"],
                        "answer": qa["answer"],
                        "source_text": qa["source_text"]
                    })
