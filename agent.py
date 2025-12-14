# ---------------------------------------------------------
#  PM SHRI KV BOLARUM AGENT  — FULLY FIXED VERSION
# ---------------------------------------------------------

import requests
import re
from bs4 import BeautifulSoup
from ddgs import DDGS                 # ✅ FIXED (new ddgs library)
from ollama import Client

# ============================
#  AI GENERATION FUNCTION
# ============================
def ai_generate(prompt, system_msg):

    client = Client(
        host="https://ollama.com",
        headers={"Authorization": "Bearer 98f24c6c5d82494cad02f633efdbd977.stdRvflCUK5KYXsceUmIZWdN"}
    )

    resp = client.chat(
        "gpt-oss:20b",
        messages=[
            {"role": "system", "content": system_msg + " (if they ask for school timings it is from 8:30 to 2:40 and principal is Venna A Rote)"},
            {"role": "user", "content": prompt},
        ]
    )

    # FIX: Return only text
    return resp["message"]["content"] if "message" in resp else resp


# ============================
#  CLASSIFICATION (FIXED)
# ============================
def is_normal_question(user_question):
    greetings = ["hi", "hello", "hey", "how are you", "who are you"]
    q = user_question.lower().strip()

    return any(g in q for g in greetings)


# ============================
#  DUCKDUCKGO SEARCH (FIXED)
# ============================
def web_search(query):
    results = []

    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=5):
            title = r.get("title", "")
            href = r.get("href", "")
            body = r.get("body", "")
            results.append(f"Title: {title}\nURL: {href}\nSnippet: {body}\n")

    return results


def format_results(results):
    if not results:
        return "No search results found."
    return "\n".join(results)


# ============================
#  TRANSLATOR
# ============================
def translate_to_english(text):
    if re.search(r"[\u0900-\u097F]", text):
        prompt = f"Translate this Hindi text to English:\n\n{text}"
        return ai_generate(prompt, "Hindi to English translator")
    return text


# ============================
#  SCRAPE STAFF PAGE
# ============================
def scrape_staff_details(url="https://bolarum.kvs.ac.in/en/staff-details/"):
    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")

        table = soup.find("table")
        if not table:
            return "No staff table found."

        rows = table.find_all("tr")
        staff_list = []

        for row in rows:
            cols = [c.get_text(strip=True) for c in row.find_all("td")]
            if len(cols) >= 2:
                staff_list.append(" | ".join(cols))

        return "\n".join(staff_list) if staff_list else "No staff data."

    except Exception as e:
        return f"Error: {e}"


# ============================
#  SCRAPE HOMEPAGE
# ============================
def scrape_official_site(question, url="https://bolarum.kvs.ac.in/"):
    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()

        soup = BeautifulSoup(res.text, "html.parser")
        text = soup.get_text(" ", strip=True).lower()

        words = [
            w for w in re.findall(r"\b\w+\b", question.lower())
            if w not in {"who", "what", "is", "the", "a", "pm", "shri", "school", "kendriya", "vidyalaya", "bolarum"}
        ]

        for w in words:
            if w in text:
                idx = text.find(w)
                snippet = text[idx:idx + 500]
                return translate_to_english(snippet)

        return "No relevant info."

    except Exception as e:
        return f"Error scraping site: {e}"


# ============================
#  ANSWER MATCH CHECK
# ============================
def answer_matches(question, answer):
    prompt = (
        f"Question: {question}\nAnswer: {answer}\n\n"
        "Reply only YES if the answer matches the question. Otherwise, NO."
    )

    resp = ai_generate(prompt, "Match checker")  
    return resp.strip().upper().startswith("YES")


# ============================
#  MAIN PROGRAM
# ============================
def main():
    print("📘 PM Shri Kendriya Vidyalaya Bolarum Info Assistant")
    print("----------------------------------------------------")

    question = input("Enter your question: ")

    # NORMAL QUESTION
    if is_normal_question(question):
        ans = ai_generate(
            f"User said: {question}. Respond like a friendly KV Bolarum assistant.",
            "Your name is Kenvi."
        )
        print("\n💬 Answer:\n", ans)
        return

    # REPHRASE QUERY
    search_query = ai_generate(
        f"Rewrite into short search query: {question}",
        "Query rephraser"
    )
    print("\n🧩 Generated Query:", search_query)

    # STAFF PAGE
    print("\n🔍 Checking staff details page...")
    staff = scrape_staff_details()

    if "Error" not in staff and "No staff" not in staff:
        staff_ans = ai_generate(
            f"Question: {question}\nStaff:\n{staff}\n\nExtract answer in one line.",
            "Staff extractor"
        )

        if answer_matches(question, staff_ans):
            print("\n🏫 Final Answer:\n", staff_ans)
            return

        print("⚠️ Not matched, trying homepage…")

    # HOMEPAGE
    print("\n🔍 Checking homepage…")
    site_data = scrape_official_site(question)

    if "Error" not in site_data and "No relevant" not in site_data:
        site_ans = ai_generate(
            f"Data: {site_data}\n\nExplain relevant answer for: {question}",
            "Homepage processor"
        )
        print("\n🏫 Final Answer:\n", site_ans)
        return

    # NORMAL SEARCH
    print("\n🔍 Using DuckDuckGo search…")
    results = web_search(search_query)
    formatted = format_results(results)

    final_ans = ai_generate(
        f"User Query: {question}\nResults:\n{formatted}\n\nGive answer in 1 line.",
        "Short responder"
    )

    print("\n🏫 Final Answer:\n", final_ans)


if __name__ == "__main__":
    main()
