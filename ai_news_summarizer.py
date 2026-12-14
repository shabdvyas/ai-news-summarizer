#!/usr/bin/env python3
"""AI News Summarizer - extractive summarisation of article text with
sentence scoring, keywords, reading time and category guessing."""
import re
from collections import Counter

STOPWORDS = set("the a an and or of to in for on with is are was were be been "
                "it this that as at by from will would can has have had not but".split())
CATEGORIES = {
    "Technology": "software app ai data computer internet phone gadget startup robot".split(),
    "Sports": "match goal team player win cricket football tournament score coach".split(),
    "Business": "market stock price company profit sales economy bank trade investors".split(),
    "Health": "doctor hospital disease vaccine health patients treatment research".split(),
    "Education": "students school exam university teacher admission scholarship".split(),
}


def sentences_of(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip())
            if len(s.strip()) > 10]


def word_frequencies(text):
    words = [w for w in re.findall(r"[a-z]+", text.lower())
             if w not in STOPWORDS and len(w) > 3]
    return Counter(words)


def summarize(text, max_sentences=3):
    sentences = sentences_of(text)
    if not sentences:
        return []
    freq = word_frequencies(text)
    peak = max(freq.values()) if freq else 1
    scored = []
    for i, s in enumerate(sentences):
        words = [w for w in re.findall(r"[a-z]+", s.lower()) if w in freq]
        score = sum(freq[w] / peak for w in words) / max(len(words), 1)
        if i == 0:
            score *= 1.25  # lead sentence usually carries the story
        scored.append((score, i, s))
    top = sorted(scored, reverse=True)[:max_sentences]
    return [s for _, _, s in sorted(top, key=lambda x: x[1])]  # original order


def keywords(text, top=6):
    return [w for w, _ in word_frequencies(text).most_common(top)]


def reading_time_minutes(text, wpm=200):
    return max(1, round(len(text.split()) / wpm))


def guess_category(text):
    low = text.lower()
    scores = {cat: sum(low.count(w) for w in words)
              for cat, words in CATEGORIES.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "General"


def analyse(title, article):
    print("=" * 56)
    print(title)
    print("=" * 56)
    print(f"Category    : {guess_category(article)}")
    print(f"Reading time: {reading_time_minutes(article)} min "
          f"({len(article.split())} words)")
    print(f"Keywords    : {', '.join(keywords(article))}")
    print("\nSummary:")
    for s in summarize(article):
        print(f"  - {s}")


SAMPLE_ARTICLE = """
Indian students are building artificial intelligence apps faster than ever before.
A new report shows that school students across India created thousands of AI
software projects this year, using free computer tools and online courses.
Teachers say the trend helps students learn data skills and problem solving early.
The report found that app building is now the most popular computer activity in
many schools, ahead of gaming. Experts believe this student software movement
will create a strong pipeline of young developers for India's technology industry.
Parents and schools are supporting the trend with computer labs and coding clubs.
The study also warned that students need guidance on safe and honest use of AI tools.
""".strip()

if __name__ == "__main__":
    analyse("Students Build AI Apps at Record Pace", SAMPLE_ARTICLE)
    print("\nEdge case (empty article):", summarize("") or "no summary available")
