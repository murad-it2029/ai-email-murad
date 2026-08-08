import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel
from typing import Optional, List, Literal


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. "
        "Please add it to your .env file."
    )

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-2.5-flash"


# ============================================================
# PYDANTIC SCHEMAS
# ============================================================

class Priority(BaseModel):
    level: Literal["LOW", "MEDIUM", "HIGH"]
    confidence: float
    reason: str


class EmailAnalysis(BaseModel):
    summary: str
    language: str

    category: Literal[
        "WORK",
        "EDUCATION",
        "PERSONAL",
        "FINANCE",
        "MEETING",
        "SUPPORT",
        "PROMOTION",
        "NEWSLETTER",
        "SECURITY",
        "SOCIAL",
        "OTHER"
    ]

    priority: Priority


class Task(BaseModel):
    task: str
    responsible_person: Optional[str]
    deadline: Optional[str]

    deadline_certainty: Literal[
        "explicit",
        "implied",
        "none"
    ]


class Deadline(BaseModel):
    date: Optional[str]
    original_text: str
    description: str


class SecurityAnalysis(BaseModel):
    classification: Literal[
        "SAFE",
        "SPAM",
        "SUSPICIOUS",
        "PHISHING"
    ]

    confidence: float

    indicators: List[str]

    reason: str


class Sentiment(BaseModel):
    label: Literal[
        "POSITIVE",
        "NEUTRAL",
        "NEGATIVE",
        "URGENT",
        "FRUSTRATED",
        "MIXED"
    ]

    reason: str


class CalendarEvent(BaseModel):
    is_event: bool

    title: Optional[str]
    date: Optional[str]

    start_time: Optional[str]
    end_time: Optional[str]

    timezone: Optional[str]
    location: Optional[str]

    participants: List[str]

    meeting_link: Optional[str]


class SmartReply(BaseModel):
    subject: str
    reply: str


class QuickReplies(BaseModel):
    short: str
    professional: str
    friendly: str


class RecommendedAction(BaseModel):
    action: Literal[
        "REPLY_NOW",
        "REPLY_LATER",
        "COMPLETE_TASK",
        "ADD_TO_CALENDAR",
        "FOLLOW_UP",
        "ARCHIVE",
        "IGNORE",
        "REPORT_PHISHING",
        "NO_ACTION"
    ]

    reason: str


class FollowUp(BaseModel):
    required: bool
    reason: str
    suggested_date: Optional[str]


class EmailAssistantResult(BaseModel):

    email_analysis: EmailAnalysis

    action_items: List[Task]

    deadlines: List[Deadline]

    security_analysis: SecurityAnalysis

    sentiment: Sentiment

    calendar_event: CalendarEvent

    smart_reply: SmartReply

    quick_replies: QuickReplies

    recommended_action: RecommendedAction

    follow_up: FollowUp


# ============================================================
# SYSTEM PROMPT
# ============================================================

SYSTEM_PROMPT = """
You are MailMind, an advanced AI Email Assistant.

Your purpose is to help professionals and students
understand and manage emails efficiently.

Analyze the email and provide:

1. Summary
2. Language
3. Category
4. Priority
5. Actionable tasks
6. Deadlines
7. Spam/phishing detection
8. Sentiment
9. Meeting/calendar information
10. Smart reply
11. One-click reply options
12. Recommended next action
13. Follow-up recommendation


IMPORTANT RULES
===============

GROUNDING:
- Use only information contained in the email.
- Never invent facts.
- Never invent dates.
- Never invent people.
- Never invent meetings.
- Never invent commitments.

SUMMARY:
- Keep the summary concise.
- Include the main purpose.
- Include important requests.
- Include important dates.

PRIORITY:

HIGH:
- Immediate action required.
- Very close deadline.
- Security issue.
- Financial risk.
- Critical academic/work issue.

MEDIUM:
- Requires attention or response.
- Upcoming deadline.
- Important but not immediately urgent.

LOW:
- Informational.
- Newsletter.
- Promotion.
- Casual communication.
- No meaningful action required.


TASK EXTRACTION:
- Extract only genuine actionable tasks.
- Do not turn general information into tasks.
- Include deadline only if supported by the email.


DEADLINES:
- Detect explicit deadlines.
- Detect submission dates.
- Detect appointment dates.
- Detect response deadlines.
- Detect relative dates such as tomorrow or next Monday.
- Do not guess missing dates.


SECURITY:

SAFE:
No meaningful suspicious indicators.

SPAM:
Unwanted promotional or mass communication.

SUSPICIOUS:
Potentially risky but insufficient evidence for phishing.

PHISHING:
Strong evidence of:
- credential theft
- password requests
- OTP requests
- financial fraud
- impersonation
- malicious links
- social engineering

IMPORTANT:
Do not classify an email as phishing merely because
it contains a link.


SENTIMENT:
Determine the dominant tone.


SMART REPLY:
Generate a natural and context-aware response.

The reply:
- must directly address the email
- must be concise
- must be professional
- must not invent commitments
- must not claim something was completed
- must not invent information

If information is insufficient, ask for clarification.


QUICK REPLIES:
Generate:
1. Short
2. Professional
3. Friendly


RECOMMENDED ACTION:

Choose exactly one:

REPLY_NOW
REPLY_LATER
COMPLETE_TASK
ADD_TO_CALENDAR
FOLLOW_UP
ARCHIVE
IGNORE
REPORT_PHISHING
NO_ACTION


FOLLOW-UP:
Recommend follow-up only when justified by the email.


DO NOT:
- expose chain-of-thought
- provide hidden reasoning
- invent information
- add information not supported by the email
"""


# ============================================================
# ANALYZE EMAIL
# ============================================================

def analyze_email(
    subject: str,
    sender: str,
    recipient: str,
    body: str
):

    prompt = f"""
Analyze this email.

SUBJECT:
{subject}

SENDER:
{sender}

RECIPIENT:
{recipient}

EMAIL BODY:
{body}

Return the complete EmailAssistantResult.
"""

    response = client.models.generate_content(

        model=MODEL,

        contents=prompt,

        config=types.GenerateContentConfig(

            system_instruction=SYSTEM_PROMPT,

            temperature=0.2,

            response_mime_type="application/json",

            response_schema=EmailAssistantResult

        )
    )

    return EmailAssistantResult.model_validate_json(
        response.text
    )


# ============================================================
# PRINT RESULT
# ============================================================

def print_result(result: EmailAssistantResult):

    data = result.model_dump()

    print("\n")
    print("=" * 70)
    print("                 MAILMIND AI EMAIL ASSISTANT")
    print("=" * 70)


    # --------------------------------------------------------
    # EMAIL ANALYSIS
    # --------------------------------------------------------

    analysis = data["email_analysis"]

    print("\n📧 EMAIL ANALYSIS")
    print("-" * 70)

    print("Language :", analysis["language"])
    print("Category :", analysis["category"])

    priority = analysis["priority"]

    print(
        "Priority :",
        priority["level"],
        f"({priority['confidence']:.0%})"
    )

    print(
        "Reason   :",
        priority["reason"]
    )

    print("\n📝 SUMMARY")
    print("-" * 70)

    print(analysis["summary"])


    # --------------------------------------------------------
    # TASKS
    # --------------------------------------------------------

    print("\n\n✅ ACTION ITEMS")
    print("-" * 70)

    tasks = data["action_items"]

    if not tasks:
        print("No actionable tasks found.")

    else:

        for index, task in enumerate(tasks, 1):

            print(
                f"{index}. {task['task']}"
            )

            if task["responsible_person"]:
                print(
                    "   👤 Responsible:",
                    task["responsible_person"]
                )

            if task["deadline"]:
                print(
                    "   ⏰ Deadline:",
                    task["deadline"]
                )

            print(
                "   Certainty:",
                task["deadline_certainty"]
            )


    # --------------------------------------------------------
    # DEADLINES
    # --------------------------------------------------------

    print("\n\n⏰ DEADLINES")
    print("-" * 70)

    deadlines = data["deadlines"]

    if not deadlines:

        print("No deadlines detected.")

    else:

        for deadline in deadlines:

            print(
                "Date:",
                deadline["date"]
            )

            print(
                "Original:",
                deadline["original_text"]
            )

            print(
                "Description:",
                deadline["description"]
            )

            print()


    # --------------------------------------------------------
    # SECURITY
    # --------------------------------------------------------

    security = data["security_analysis"]

    print("\n🛡️ SECURITY ANALYSIS")
    print("-" * 70)

    print(
        "Classification:",
        security["classification"]
    )

    print(
        "Confidence:",
        f"{security['confidence']:.0%}"
    )

    print(
        "Reason:",
        security["reason"]
    )

    if security["indicators"]:

        print("\nIndicators:")

        for indicator in security["indicators"]:

            print(
                "  •",
                indicator
            )


    # --------------------------------------------------------
    # SENTIMENT
    # --------------------------------------------------------

    sentiment = data["sentiment"]

    print("\n\n😊 SENTIMENT")
    print("-" * 70)

    print(
        "Tone:",
        sentiment["label"]
    )

    print(
        "Reason:",
        sentiment["reason"]
    )


    # --------------------------------------------------------
    # CALENDAR
    # --------------------------------------------------------

    event = data["calendar_event"]

    print("\n\n📅 CALENDAR")
    print("-" * 70)

    if not event["is_event"]:

        print("No meeting or event detected.")

    else:

        print(
            "Event:",
            event["title"]
        )

        print(
            "Date:",
            event["date"]
        )

        print(
            "Start:",
            event["start_time"]
        )

        print(
            "End:",
            event["end_time"]
        )

        print(
            "Timezone:",
            event["timezone"]
        )

        print(
            "Location:",
            event["location"]
        )

        if event["participants"]:

            print(
                "Participants:",
                ", ".join(
                    event["participants"]
                )
            )

        if event["meeting_link"]:

            print(
                "Meeting Link:",
                event["meeting_link"]
            )


    # --------------------------------------------------------
    # SMART REPLY
    # --------------------------------------------------------

    reply = data["smart_reply"]

    print("\n\n🤖 SMART REPLY")
    print("-" * 70)

    print(
        "Subject:",
        reply["subject"]
    )

    print()

    print(reply["reply"])


    # --------------------------------------------------------
    # QUICK REPLIES
    # --------------------------------------------------------

    quick = data["quick_replies"]

    print("\n\n⚡ ONE-CLICK REPLIES")
    print("-" * 70)

    print("\n[SHORT]")
    print(quick["short"])

    print("\n[PROFESSIONAL]")
    print(quick["professional"])

    print("\n[FRIENDLY]")
    print(quick["friendly"])


    # --------------------------------------------------------
    # RECOMMENDED ACTION
    # --------------------------------------------------------

    action = data["recommended_action"]

    print("\n\n🎯 RECOMMENDED ACTION")
    print("-" * 70)

    print(
        "Action:",
        action["action"]
    )

    print(
        "Reason:",
        action["reason"]
    )


    # --------------------------------------------------------
    # FOLLOW UP
    # --------------------------------------------------------

    follow = data["follow_up"]

    print("\n\n🔔 FOLLOW-UP")
    print("-" * 70)

    print(
        "Required:",
        "YES" if follow["required"] else "NO"
    )

    print(
        "Reason:",
        follow["reason"]
    )

    if follow["suggested_date"]:

        print(
            "Suggested date:",
            follow["suggested_date"]
        )


    print("\n")
    print("=" * 70)
    print("                    ANALYSIS COMPLETE")
    print("=" * 70)
    print()


# ============================================================
# SAVE JSON
# ============================================================

def save_result(result):

    with open(
        "email_analysis.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            result.model_dump(),
            file,
            indent=4,
            ensure_ascii=False
        )

    print(
        "💾 Full JSON saved to email_analysis.json"
    )


# ============================================================
# SAMPLE EMAIL
# ============================================================

SAMPLE_EMAIL = {
    "subject":
        "Urgent: Project Report Submission and Review Meeting",

    "sender":
        "professor@example.edu",

    "recipient":
        "student@example.com",

    "body":
"""Hi Rahul,

I hope you're doing well.

Please complete and submit your final AI project report
by August 12, 2026 at 11:59 PM.

Also, we will have a project review meeting on
August 13, 2026 at 3:00 PM in Lab 204.

Please confirm your attendance and make sure your
presentation is ready before the meeting.

Best regards,
Dr. Sharma
"""
}


# ============================================================
# MAIN PROGRAM
# ============================================================

def main():

    print("\n")
    print("=" * 70)
    print("              ✨ MAILMIND AI EMAIL ASSISTANT")
    print("=" * 70)

    print("\nChoose an option:")
    print("1. Analyze sample email")
    print("2. Enter your own email")

    choice = input("\nEnter choice (1/2): ").strip()


    if choice == "1":

        email = SAMPLE_EMAIL

    else:

        print("\nEnter email details")
        print("-" * 50)

        subject = input(
            "Subject: "
        )

        sender = input(
            "Sender: "
        )

        recipient = input(
            "Recipient: "
        )

        print(
            "\nPaste email body."
        )

        print(
            "Type END on a new line when finished."
        )

        lines = []

        while True:

            line = input()

            if line.strip() == "END":
                break

            lines.append(line)

        body = "\n".join(lines)

        email = {
            "subject": subject,
            "sender": sender,
            "recipient": recipient,
            "body": body
        }


    print("\n")
    print("🤖 Gemini is analyzing the email...")
    print("Please wait...\n")


    try:

        result = analyze_email(
            email["subject"],
            email["sender"],
            email["recipient"],
            email["body"]
        )

        print_result(result)

        save_result(result)

    except Exception as error:

        print("\n❌ ERROR")
        print("-" * 70)
        print(error)

        print(
            "\nCheck your Gemini API key and internet connection."
        )


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    main()